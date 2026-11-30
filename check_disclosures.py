"""관심기업(watchlist.json)의 최근 공시를 조회해 표로 출력한다."""
import json
import os
from datetime import date, timedelta

from dart_client import call

DAYS = 7  # 최근 며칠 치를 볼지
LINK = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo={}"
STATE_PATH = "state/last_seen.json"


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
