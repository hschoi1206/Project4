# 프로젝트: DART 공시 모니터링 (바이브코딩 연습)

## 0. 먼저 할 일
이 문서를 읽고 리포 루트에 `CLAUDE.md`로 저장한 뒤, "6. 첫 마일스톤"부터 진행해라.
코드를 쓰기 전에 아래 "7. 시작 전 확인"의 질문에 답을 받아라.

## 1. 목표
- 금융감독원 OpenDART API로 관심기업의 공시를 조회하고, 신규 공시를 알려주는 개인 도구를 만든다.
- 최종 그림: 매일 아침 관심기업의 신규 공시를 확인하고, 있으면 카카오톡 "나와의 채팅"으로 기업명·공시 제목·원문 링크를 보낸다.
- 실사용보다 **학습이 목적**이다. 작동하는 최소 단위를 단계별로 쌓는다.

## 2. 사용자 컨텍스트
- 사용자는 비개발자이고, 아이패드의 Claude 앱으로 작업한다. 터미널을 직접 다루기 어렵다.
- 모든 설명과 커밋 메시지, 주석은 한국어로 작성한다.
- 코드는 짧고 읽기 쉽게 쓰고, **무엇을 왜 만들었는지** 매 단계 2~3줄로 설명해라 (학습용).

## 3. 절대 규칙 (보안)
- DART API 키는 환경변수 `DART_API_KEY`로만 읽는다.
- 키를 코드, 커밋, 로그, 출력, 채팅창에 절대 노출하지 마라.
- `.env`는 `.gitignore`에 먼저 등록한 뒤 사용한다. 키 값은 사용자가 환경변수/시크릿으로 직접 등록한다. 대화로 키를 받지 마라.
- API 호출 시 URL 전체를 로그로 찍지 마라 (쿼리에 키가 포함된다).

## 4. OpenDART API 메모 (공식 문서로 재확인할 것)
- Base: `https://opendart.fss.or.kr/api/`, 모든 호출에 `crtfc_key` 파라미터 필요.
- 기업 식별은 종목코드가 아니라 `corp_code`(8자리)다. `corpCode.xml`(zip) 고유번호 파일로 기업명 → corp_code 매핑을 만든다.
- 주요 엔드포인트
  - `list.json`: 공시검색 (`corp_code`, `bgn_de`, `end_de`, `page_no`, `page_count`)
  - `company.json`: 기업 기본정보
  - `fnlttSinglAcnt.json`: 주요 재무계정
  - `fnlttSinglAcntAll.json`: 전체 재무제표
  - `fnlttSinglIndx.json`: 주요 재무지표
- 응답의 `status`가 `"000"`이면 정상, 그 외는 오류 또는 데이터 없음/한도 초과일 수 있으니 반드시 처리한다.
- 공시 원문 링크: `https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}`
- 보고서 코드: 11011 사업, 11012 반기, 11013 1분기, 11014 3분기.
- 일일 호출 한도가 있으니 불필요한 반복 호출을 피한다.

## 5. 기술 스택과 구조
- Python 3.11+, 표준 라이브러리 우선, HTTP는 `httpx` 또는 `requests` 중 하나.
- 구조(필요할 때만 파일을 늘린다)
  - `dart_client.py`: API 호출 래퍼 (키 로딩, 오류 처리)
  - `watchlist.json`: 관심기업 목록 (기업명, corp_code)
  - `check_disclosures.py`: 신규 공시 조회 실행 스크립트
  - `state/last_seen.json`: 마지막으로 처리한 접수번호(rcept_no) 기록 (중복 방지)
  - `README.md`: 실행 방법 (비개발자도 따라 할 수 있게)

## 6. 마일스톤 (한 번에 하나만, 끝나면 멈추고 보고)
1. **M1 연결 확인**: `DART_API_KEY`로 `company.json`을 1회 호출해 성공 여부를 확인한다. 외부 접속이 막혀 있으면 즉시 알리고 원인을 설명해라.
2. **M2 기업 코드 매핑**: `corpCode.xml`을 받아 기업명 → corp_code 검색 함수를 만든다.
3. **M3 공시 조회**: 관심기업 3곳(사용자에게 질문)의 최근 공시를 `list.json`으로 조회해 표 형태로 출력한다.
4. **M4 신규 판별**: `last_seen.json`으로 이미 본 공시를 제외하고 신규만 출력한다.
5. **M5 알림 문안**: 신규 공시를 "기업명 / 공시 제목 / 링크" 형식으로 만들고, 총 **200자 이내**로 압축한다 (3건 초과 시 "외 N건").
6. **M6 이후 (별도 논의)**: 카카오톡 발송 자동화(나챗), MCP 서버화, 분석 리포트. 지금은 구현하지 마라.

참고: 카카오톡 "나에게 보내기"는 Claude의 PlayMCP 커넥터 도구로만 연결되어 있다. 코드에서 직접 호출하는 구조가 아니니, M5까지는 문안 생성까지만 하고 발송 방식은 M6에서 사용자와 정한다.

## 7. 시작 전 확인 (사용자에게 질문할 것)
- 관심기업 3곳은?
- 클라우드 세션 환경변수에 `DART_API_KEY`를 등록했는가?
- 이 리포의 기존 파일/구조와 충돌하는 부분은 없는가? (먼저 리포 현황을 훑고 알려라)

### 확인 완료 (2026-11-30)
- 관심기업: **삼성전자, SK하이닉스, SK에코플랜트** (SK에코플랜트는 비상장이지만 DART 공시 대상이라 corp_code로 조회 가능)
- `DART_API_KEY`: Claude 클라우드 환경 **Project4**의 환경변수로 등록 완료 (새 세션부터 적용)
- 네트워크: Project4 환경에서 `opendart.fss.or.kr` 접속 허용됨
- 리포 충돌: 없음 (기존 파일은 `CLAUDE.md`, `.claude/skills/`뿐). HTTP는 `requests` 사용 (설치되어 있음, `httpx`는 없음)

## 8. 작업 방식
- 큰 변경 전에 계획을 3줄로 먼저 보여주고 승인받는다.
- 각 마일스톤 완료 시: 만든 것, 실행 결과, 다음 단계 제안을 간단히 보고하고 커밋한다.
- 막히면 추측으로 밀어붙이지 말고 원인과 선택지를 보고해라.

---

<!-- Source: github.com/forrestchang/andrej-karpathy-skills (CLAUDE.md, unmodified). Installed into this repo; no license file was found upstream. -->

# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
