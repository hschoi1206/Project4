"""관심기업(watchlist.json)의 최근 공시를 조회해
1) 웹페이지(docs/index.html)를 만들고 2) 카톡용 짧은 요약(링크 1개)을 출력한다.
사용법: python check_disclosures.py            (실사용: 본 공시를 last_seen.json에 기록)
        python check_disclosures.py --no-save  (시험: 기록을 무시하고 전부 신규로 취급, 저장 안 함)"""
import html
import json
import os
import re
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from dart_client import call

DAYS = 7  # 최근 며칠 치를 볼지
LINK = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo={}"
PAGE_URL = "https://hschoi1206.github.io/Project4/"  # GitHub Pages 주소 (main 브랜치 /docs)
PAGE_PATH = "docs/index.html"
STATE_PATH = "state/last_seen.json"
MSG_PATH = "state/message.txt"  # 카톡 문안 전달용 (첫 줄: 날짜, 다음 줄부터: 문안. 알릴 게 없으면 날짜만)
MAX_LEN = 200  # 카톡 문안 최대 글자 수 (카톡 도구 한도)
TITLE_MAX = 18  # 축약 제목 최대 글자 수 (카톡에서 줄바꿈 안 나게)
# 알림·페이지에서 뺄 공시 유형 (건수가 많고 중요도가 낮음)
EXCLUDE = ["임원ㆍ주요주주특정증권등소유상황보고서"]
# 카톡으로 알릴 '주요 공시' 유형 (제목에 이 말이 들어가면 주요). 나머지는 페이지에만 표시
MAJOR = ["주요사항보고서", "사업보고서", "반기보고서", "분기보고서",
         "최대주주등의주식보유변동", "채무보증결정", "채무인수결정"]
# 제목 축약 규칙: (찾을 패턴, 바꿀 말). 위에서부터 순서대로 적용한다.
ABBR = [
    (r"^주요사항보고서\((.+)\)$", r"\1"),
    (r"^대규모기업집단현황공시\[분기별공시.*\]$", "대규모기업집단현황(분기)"),
    (r"^대규모기업집단현황공시\[연1회공시.*\]$", "대규모기업집단현황(연간)"),
    (r"^최대주주등의주식보유변동$", "최대주주 지분 변동"),
    (r"ㆍ", "·"),
]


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


def abbr(title):
    """긴 공시 제목을 규칙(ABBR)으로 줄이고, 그래도 길면 TITLE_MAX자에서 자른다."""
    fix = title.startswith("[기재정정]")  # 정정 공시는 앞에 '(정정)'만 붙이고 나머지는 같은 규칙
    title = title.removeprefix("[기재정정]")
    for pat, rep in ABBR:
        title = re.sub(pat, rep, title)
    title = ("(정정) " if fix else "") + title.strip()
    return title if len(title) <= TITLE_MAX else title[:TITLE_MAX - 1] + "…"


def make_summary(rows, today):
    """신규 '주요' 공시를 카톡 1통(MAX_LEN자 이내) 요약으로 만든다. 상세는 웹페이지 링크로.
    신규 주요 공시가 없으면 None (기타 공시만 있는 날은 카톡을 보내지 않는다)."""
    new = [r for r in rows if r["new"] and r["major"]]
    if not new:
        return None
    tail = f"▶ {PAGE_URL}"
    lines = [f"[공시 알림 {today.month}/{today.day}]"]
    for name in dict.fromkeys(r["name"] for r in new):  # 기업 순서 유지
        mine = [r for r in new if r["name"] == name]
        etc = sum(1 for r in rows if r["new"] and not r["major"] and r["name"] == name)
        lines.append(f"{name} 주요 {len(mine)}건" + (f" · 기타 {etc}건" if etc else ""))
        for i, r in enumerate(mine):
            more = f"· 외 {len(mine) - i}건"
            if len("\n".join(lines + [f"· {r['short']}", more, tail])) > MAX_LEN:
                lines.append(more)  # 넘치면 나머지는 '외 N건' (전체는 웹페이지에 있음)
                break
            lines.append(f"· {r['short']}")
    return "\n".join(lines + [tail])


def make_page(rows, updated):
    """최근 DAYS일 공시를 카드 목록 HTML로 만든다. 신규 공시엔 NEW 표시."""
    cards = []
    for r in rows:
        badge = ('<span class="major">주요</span>' if r["major"] else "") + \
                ('<span class="new">NEW</span>' if r["new"] else "")
        d = r["date"]
        cards.append(f"""
    <a class="card{' major-card' if r['major'] else ''}" href="{r['link']}">
      <div class="meta">{d[:4]}.{d[4:6]}.{d[6:]} · {html.escape(r['name'])} {badge}</div>
      <div class="title">{html.escape(r['short'])}</div>
      <div class="full">{html.escape(r['title'])}</div>
    </a>""")
    body = "".join(cards) or '<p class="empty">최근 공시가 없습니다.</p>'
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>공시 알림</title>
<style>
  body {{ font-family: -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", sans-serif;
         margin: 0; padding: 16px; background: #f4f5f7; color: #1d1d1f; }}
  h1 {{ font-size: 20px; margin: 4px 0; }}
  .sub {{ color: #6e6e73; font-size: 13px; margin-bottom: 16px; }}
  .card {{ display: block; background: #fff; border-radius: 12px; padding: 14px 16px;
           margin-bottom: 10px; text-decoration: none; color: inherit;
           box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .meta {{ font-size: 12px; color: #6e6e73; }}
  .title {{ font-size: 17px; font-weight: 600; margin: 4px 0; }}
  .full {{ font-size: 13px; color: #6e6e73; }}
  .new {{ background: #ff3b30; color: #fff; border-radius: 4px; padding: 1px 5px;
          font-size: 11px; font-weight: 700; margin-left: 4px; }}
  .major {{ background: #0a84ff; color: #fff; border-radius: 4px; padding: 1px 5px;
            font-size: 11px; font-weight: 700; margin-left: 4px; }}
  .major-card {{ border-left: 4px solid #0a84ff; }}
  .empty {{ color: #6e6e73; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background: #000; color: #f5f5f7; }}
    .card {{ background: #1c1c1e; box-shadow: none; }}
  }}
</style>
</head>
<body>
  <h1>공시 알림</h1>
  <div class="sub">최근 {DAYS}일 · 갱신 {updated} · 카드를 누르면 DART 원문<br>
  <span class="major">주요</span> 표시만 카톡으로 알립니다</div>{body}
</body>
</html>
"""


if __name__ == "__main__":
    test = "--no-save" in sys.argv
    with open("watchlist.json", encoding="utf-8") as f:
        watchlist = json.load(f)

    seen = {} if test else load_seen()
    rows = []
    for corp in watchlist:
        code = corp["corp_code"]
        fetched = fetch(code)
        old = set(seen.get(code, []))
        for d in fetched:
            title = d["report_nm"].strip()
            if any(x in title for x in EXCLUDE):
                continue
            rows.append({"date": d["rcept_dt"], "name": corp["name"], "title": title,
                         "short": abbr(title), "link": LINK.format(d["rcept_no"]),
                         "new": d["rcept_no"] not in old,
                         "major": any(x in title for x in MAJOR)})
        # 조회 기간 안의 접수번호만 남긴다 (기간 밖은 다시 조회되지 않으므로 기억할 필요 없음)
        seen[code] = sorted(d["rcept_no"] for d in fetched)
    if not test:
        save_seen(seen)
    rows.sort(key=lambda r: r["date"], reverse=True)  # 최신 접수일이 위로

    now = datetime.now(ZoneInfo("Asia/Seoul"))
    os.makedirs("docs", exist_ok=True)
    with open(PAGE_PATH, "w", encoding="utf-8") as f:
        f.write(make_page(rows, now.strftime("%Y-%m-%d %H:%M")))

    print(f"최근 {DAYS}일 공시 {len(rows)}건 (신규 {sum(r['new'] for r in rows)}건) → {PAGE_PATH}")
    for r in rows:
        print(f"{'NEW ' if r['new'] else '    '}{'주요 ' if r['major'] else '    '}{r['date']} {r['name']} | {r['short']} | {r['title']}")

    msg = make_summary(rows, now.date())
    if not test:  # 예약 작업(Claude)이 이 파일을 읽어 오늘 날짜 문안이면 카톡으로 보낸다
        today = now.strftime("%Y-%m-%d")
        prev = open(MSG_PATH, encoding="utf-8").read() if os.path.exists(MSG_PATH) else ""
        # 하루 여러 번 실행되므로, 오늘 앞선 실행이 만든 문안을 빈 문안으로 덮어쓰지 않는다
        if msg or not prev.startswith(today):
            with open(MSG_PATH, "w", encoding="utf-8") as f:
                f.write(today + "\n" + (msg + "\n" if msg else ""))
    print("\n[카톡 문안]")
    print(f"{msg}\n({len(msg)}자)" if msg else "(알릴 신규 공시 없음)")
