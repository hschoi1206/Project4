# DART 공시 알림 (SK에코플랜트)

관심기업의 새 공시를 DART에서 확인해 웹페이지로 정리하고, **주요 공시가 있을 때만** 카카오톡 "나와의 채팅"으로 알려줍니다.

- 웹페이지: https://hschoi1206.github.io/Project4/ (최근 7일 공시, `docs/index.html`)
- 자동 실행: Claude 예약 작업이 **평일 08:40(한국시간)**에 아래 절차를 수행합니다.

## 매일 실행 절차 (예약 작업이 따르는 순서)
1. `main` 최신 상태에서 `python3 check_disclosures.py` 실행
   - 새 공시를 찾고 `state/last_seen.json`에 기록, `docs/index.html` 생성
   - 마지막에 `[카톡 문안]`을 출력 (주요 신규 공시가 없으면 "(알릴 신규 공시 없음)")
2. `docs/index.html`, `state/last_seen.json` 두 파일만 커밋해 `main`에 바로 푸시
3. GitHub Pages 배포(`pages build and deployment`)가 끝날 때까지 대기
4. 카톡 문안이 있으면 PlayMCP 카톡 "나에게 보내기"로 그대로 1통 발송, 없으면 보내지 않음

## 설정 바꾸기
| 바꾸고 싶은 것 | 고칠 곳 |
|---|---|
| 관심기업 | `watchlist.json` (기업명, corp_code) |
| 카톡으로 알릴 공시 유형 | `check_disclosures.py`의 `MAJOR` 목록 |
| 아예 뺄 공시 유형 | `check_disclosures.py`의 `EXCLUDE` 목록 |
| 제목 줄이는 규칙 | `check_disclosures.py`의 `ABBR` 목록 |

## 직접 시험해 보기
- `python3 check_disclosures.py --no-save` : 기록을 무시하고 전부 신규로 취급, `last_seen.json`은 바꾸지 않음
- DART API 키는 환경변수 `DART_API_KEY`로만 읽습니다 (코드·커밋에 넣지 않음)
