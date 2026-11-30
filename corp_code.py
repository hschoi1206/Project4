"""기업명 → corp_code 검색.

DART 고유번호 파일(corpCode.xml, zip)을 한 번만 받아 cache/ 에 저장하고 재사용한다.
(매번 받으면 일일 호출 한도를 낭비하므로)
"""
import io
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

import requests

from dart_client import BASE_URL, _get_key

CACHE_PATH = "cache/CORPCODE.xml"


def download():
    """corpCode.xml(zip)을 받아 압축을 풀어 cache/ 에 저장한다."""
    resp = requests.get(BASE_URL + "corpCode.xml",
                        params={"crtfc_key": _get_key()}, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP 오류 {resp.status_code} (corpCode.xml)")
    # 정상이면 zip 파일, 오류면 zip 이 아닌 짧은 메시지가 온다
    if not zipfile.is_zipfile(io.BytesIO(resp.content)):
        raise RuntimeError("DART 오류: " + resp.text[:200])
    os.makedirs("cache", exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
        with open(CACHE_PATH, "wb") as f:
            f.write(z.read("CORPCODE.xml"))


def load():
    """캐시된 파일을 읽어 [{corp_code, corp_name, stock_code}, ...] 를 돌려준다."""
    if not os.path.exists(CACHE_PATH):
        download()
    root = ET.parse(CACHE_PATH).getroot()
    return [
        {
            "corp_code": item.findtext("corp_code"),
            "corp_name": item.findtext("corp_name"),
            "stock_code": (item.findtext("stock_code") or "").strip(),
        }
        for item in root.iter("list")
    ]


def search(name):
    """기업명으로 검색. 정확히 같은 이름을 먼저, 그다음 포함된 이름을 돌려준다."""
    corps = load()
    exact = [c for c in corps if c["corp_name"] == name]
    partial = [c for c in corps if name in c["corp_name"] and c not in exact]
    results = exact + partial
    # DART 등록명은 'SK' 대신 '에스케이'로 적힌 경우가 있다 (예: 에스케이에코플랜트)
    if not results and "SK" in name:
        return search(name.replace("SK", "에스케이"))
    return results


if __name__ == "__main__":
    # 사용 예: python3 corp_code.py 삼성전자 SK하이닉스
    for name in sys.argv[1:]:
        results = search(name)
        print(f"\n[{name}] {len(results)}건")
        for c in results[:5]:
            print(f"  {c['corp_name']:<20} corp_code={c['corp_code']}  종목코드={c['stock_code'] or '(비상장)'}")
