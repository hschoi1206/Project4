"""관심기업(watchlist.json)의 최근 공시를 조회해 표로 출력한다."""
import json
from datetime import date, timedelta

from dart_client import call

DAYS = 7  # 최근 며칠 치를 볼지
LINK = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo={}"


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

    rows = []
    for corp in watchlist:
        for d in fetch(corp["corp_code"]):
            rows.append((d["rcept_dt"], corp["name"], d["report_nm"].strip(), LINK.format(d["rcept_no"])))
    rows.sort(reverse=True)  # 최신 접수일이 위로

    print(f"최근 {DAYS}일 공시 {len(rows)}건\n")
    print("| 접수일 | 기업 | 공시 제목 | 링크 |")
    print("|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
