"""OpenDART API 호출 래퍼.

- API 키는 환경변수 DART_API_KEY 에서만 읽는다.
- 키가 쿼리에 들어가므로 요청 URL 은 절대 출력하지 않는다.
"""
import os

import requests

BASE_URL = "https://opendart.fss.or.kr/api/"


def _get_key():
    key = os.environ.get("DART_API_KEY")
    if not key:
        raise RuntimeError("환경변수 DART_API_KEY 가 설정되어 있지 않습니다.")
    return key


def call(endpoint, **params):
    """DART API 를 호출해 JSON(dict)을 돌려준다. status 가 '000'이 아니면 오류를 낸다."""
    params["crtfc_key"] = _get_key()
    resp = requests.get(BASE_URL + endpoint, params=params, timeout=10)
    if resp.status_code != 200:
        # raise_for_status()는 오류 메시지에 URL(키 포함)을 담으므로 쓰지 않는다
        raise RuntimeError(f"HTTP 오류 {resp.status_code} ({endpoint})")
    data = resp.json()
    if data.get("status") == "013":
        # 013 = 조회된 데이터 없음 (오류가 아니므로 빈 목록으로 돌려준다)
        return {"list": []}
    if data.get("status") != "000":
        raise RuntimeError(f"DART 오류 {data.get('status')}: {data.get('message')}")
    return data


if __name__ == "__main__":
    # M1 연결 확인: 삼성전자(corp_code 00126380) 기본정보 1회 조회
    info = call("company.json", corp_code="00126380")
    print("연결 성공!")
    print("회사명:", info["corp_name"])
    print("대표자:", info["ceo_nm"])
    print("종목코드:", info["stock_code"])
