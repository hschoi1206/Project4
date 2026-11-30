"""관심기업(watchlist.json)의 최근 공시를 조회해 표로 출력한다."""
import json
import os
from datetime import date, timedelta

from dart_client import call

DAYS = 7  # 최근 며칠 치를 볼지
LINK = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo={}"
STATE_PATH = "state/last_seen.json"
MAX_LEN = 200  # 알림 문안 최대 글자 수 (카톡 도구 한도)
TITLE_MAX = 18  # 제목 최대 글자 수 (카톡에서 줄바꿈 안 나게)
# 알림에서 뺄 공시 유형 (건수가 많고 중요도가 낮음)
EXCLUDE = ["임원ㆍ주요주주특정증권등소유상황보고서"]


def load_seen():
    """이미 본 접수번호 목록 {corp_code: [rcept_no, ...]} 을 읽는다. 없으면 빈 dict."""
    if not os.path.exists(STATE_PATH):
        return {}
    with open(STATE_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_seen(seen):
    os.makedirs("state", exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(seen, f, ensure_ascii=False, indent=2)


def fetch(corp_code):
    """한 기업의 최근 DAYS일 공시 목록을 돌려준다 (기업당 API 1회 호출)."""
    end = date.today()
    bgn = end - timedelta(days=DAYS)
    data = call("list.json", corp_code=corp_code,
                bgn_de=bgn.strftime("%Y%m%d"), end_de=end.strftime("%Y%m%d"),
                page_count=100)
    return data["list"]


def short(title):
    """카톡 말풍선 한 줄(한글 약 20자)에 들어가도록 제목을 줄인다."""
    return title if len(title) <= TITLE_MAX else title[:TITLE_MAX - 1] + "…"


def make_message(rows):
    """신규 공시를 기업별로 묶어 MAX_LEN자 이내 문안을 만든다.
    형식: '[기업명]' 줄 아래에 '· 짧은 제목' 줄과 링크 줄. 못 넣은 건은 '외 N건'.
    알릴 것이 없으면 None."""
    items = [r for r in rows if not any(x in r[2] for x in EXCLUDE)]
    if not items:
        return None
    items.sort(key=lambda r: (r[1], r[0]), reverse=True)  # 기업별로 모으고, 그 안에서 최신순
    lines, count, prev = [], 0, None
    for i, (_, name, title, link) in enumerate(items):
        add = ([f"[{name}]"] if name != prev else []) + [f"· {short(title)}", link]
        rest = len(items) - i - 1
        tail = f"\n외 {rest}건" if rest else ""
        if len("\n".join(lines + add) + tail) > MAX_LEN:
            break
        lines += add
        count += 1
        prev = name
    if not count:  # 링크까지 넣으면 넘칠 때는 제목만
        lines = [f"[{items[0][1]}]", f"· {short(items[0][2])}"]
        count = 1
    rest = len(items) - count
    return "\n".join(lines) + (f"\n외 {rest}건" if rest else "")


if __name__ == "__main__":
    with open("watchlist.json", encoding="utf-8") as f:
        watchlist = json.load(f)

    seen = load_seen()
    rows = []
    for corp in watchlist:
        code = corp["corp_code"]
        fetched = fetch(code)
        old = set(seen.get(code, []))
        for d in fetched:
            if d["rcept_no"] not in old:
                rows.append((d["rcept_dt"], corp["name"], d["report_nm"].strip(), LINK.format(d["rcept_no"])))
        # 조회 기간 안의 접수번호만 남긴다 (기간 밖은 다시 조회되지 않으므로 기억할 필요 없음)
        seen[code] = sorted(d["rcept_no"] for d in fetched)
    save_seen(seen)
    rows.sort(reverse=True)  # 최신 접수일이 위로

    print(f"최근 {DAYS}일 신규 공시 {len(rows)}건\n")
    print("| 접수일 | 기업 | 공시 제목 | 링크 |")
    print("|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")

    msg = make_message(rows)
    print("\n[알림 문안]")
    print(msg if msg else "(알릴 신규 공시 없음)")
    if msg:
        print(f"({len(msg)}자)")
