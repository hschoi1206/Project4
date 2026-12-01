# DART 공시 알림 (SK에코플랜트)

관심기업의 새 공시를 DART에서 확인해 웹페이지로 정리하고, **주요 공시가 있을 때만** 카카오톡 "나와의 채팅"으로 알려줍니다.

- 웹페이지: https://hschoi1206.github.io/Project4/ (최근 7일 공시, `docs/index.html`)
- 자동 실행은 두 단계로 나뉩니다.

| 순서 | 담당 | 시각 (평일) | 하는 일 |
|---|---|---|---|
| ① | GitHub Actions (`.github/workflows/daily.yml`) | 07:07 / 07:37 / 08:07 (예약 실행이 빠지는 경우 대비 3회) | `check_disclosures.py` 실행 → `state/last_seen.json`, `docs/index.html`, `state/message.txt` 갱신 → main 푸시 |
| ② | Claude 예약 작업 (매번 새 세션) | 08:40 | `state/message.txt`를 읽어 첫 줄이 오늘 날짜이고 문안이 있으면 PlayMCP 카톡 "나에게 보내기"로 1통 발송 |

- DART API 키: GitHub 리포 Secrets의 `DART_API_KEY` (Actions용), Claude 환경변수 `DART_API_KEY` (직접 시험용)
- 수동 실행: GitHub 리포 → Actions → "DART 공시 확인" → Run workflow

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
