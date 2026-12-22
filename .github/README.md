# Sant'Anna-Kang Workflow 연구실 배포본

한국어 | [English](../README.md)

AI와 함께 논문을 쓰면서도, 분석의 모든 과정을 내 말로 설명할 수 있게 도와주는 작업 공간이에요.

Claude Code로 새 논문의 분석을 단계(stage)별로 나눠 진행해요. 단계마다 내가 먼저 쓰고 승인한 것만 Claude가 실행해요. 그래서 지도교수님께 표본과 식을 왜 그렇게 골랐는지 직접 설명할 수 있어요.

- 처음 설치한다면 [시작하기.md](../시작하기.md)를 따라 하세요.
- 단계별 사용법은 [사용설명서.md](../사용설명서.md)에 있어요.
- 이 페이지는 두 문서의 내용을 짧게 모은 안내예요.

## 1. 왜 만들었나요

AI에게 분석을 맡기면 AI가 70~80%를 끝내고 보고하는 동안 나는 20%만 따라가게 될 때가 많아요. 그러면 분석 과정을 설명하기 어려워요.

AI가 쓴 코드는 오류 없이 돌아가도 결과가 틀릴 수 있어요. 자료를 합치는 병합(merge)이나 결측치(missing value) 처리가 잘못되면, 추정치(estimate)가 아무 경고 없이 달라져요.

이 워크플로는 이 두 문제를 줄이려고 만들었어요.

## 2. 두 가지 약속

1. **내가 먼저 쓰고, Claude는 그다음에 말해요.** 내가 예상, 요약, 해석을 쓴 뒤에 Claude가 예상 표본 크기(N), 병합의 대응 관계(일대일 one-to-one, 다대일 many-to-one), 결과의 해석을 보여 줘요. 조작의 목적은 Claude가 먼저 말해도 돼요.
2. **내가 승인한 것만 실행해요.** 예외는 두 가지예요. 정해진 읽기 전용 진단(read-only diagnostics)과 탐색 폴더 `explorations/` 안의 작업이에요. 둘 다 내가 자리에 있을 때만 해요.

내가 이해했는지는 내가 직접 쓴 글(예상, 표본 정의, 요약, 해석)로 확인해요. Claude가 만든 보고서를 읽은 것만으로는 확인한 것으로 보지 않아요.

## 3. 어떤 논문에 쓰나요

새 논문에 써요. 원자료나 메모 초안이 있어도, 그 논문의 이전 분석 스크립트나 원고가 없으면 새 논문이에요. 이미 진행 중인 논문은 지금 하던 방식 그대로 이어 가요. 새 논문인지 애매하면 Claude가 실행하기 전에 물어봐요.

연구질문 메모를 쓸 때 판을 하나 골라요.

- **가벼운 판(`light`)**: 텀페이퍼(term paper)에 권해요. 사양 카드(specification card)는 핵심 표 1~2개에만 써요.
- **전체 판(`full`)**: 학술지 논문에 권해요. 사양 카드를 주요 표마다 쓰고, 다른 모델이 주요 표 2~3개를 따로 다시 만들어 보는 독립 재현(independent replication)을 더해요.

## 4. 단계별로 하는 일

평소처럼 한국어로 말하면 돼요. 예를 들어 "새 논문 시작할게", "자료 읽어줘", "표 2 회귀 돌려줘"라고 말하면 그 단계의 스킬(skill)이 불리도록 만들었어요.

| 단계 | 내가 하는 일 | Claude가 하는 일 |
| --- | --- | --- |
| 0. 연구질문 메모(research question memo), `sk-rq-memo` | 질문, 중요성, 예상 기여, 식별(identification)의 핵심을 반 쪽으로 써요. 저널 논문이면 목표 저널, 논문 종류, 단어 수와 그림·표 수 예산도 써요. | 메모를 다 쓰면 비평해요. 메모를 대신 쓰지 않아요. 원하면 가장 가까운 논문을 확인해 줘요(판정은 하지 않아요). |
| 1. 자료 읽기, `sk-sample-step` | 읽기 전에 의도한 표본(관측 단위, 연도, 결측 부호 등)을 써요. | 원파일을 글자 그대로 읽은 목록과 읽기 코드를 보여 주고, 승인하면 실행해요. |
| 2. 표본 만들기, `sk-sample-step` | 조작(operation)마다 실행 뒤에 성립해야 할 조건을 써요. | 내 조건을 단언(assertion)으로 옮긴 코드를 보여 주고, 승인하면 실행해요. |
| 3. 사양 카드, `sk-spec-card` | 예상 부호와 크기를 쓰고 카드를 승인해요. | 추정 대상, 표본, 식, 코드 초안을 준비해요. |
| 4. 추정(estimation), `sk-spec-card` | 결과를 보고 2~3문장 요약을 먼저 써요. | 승인한 사양만 실행하고, 실제로 적용된 옵션을 출력해요. |
| 5. 질문 점검, `sk-question-check` | 확인 질문 두 개에 답하고, 질문이나 주장이 바뀌었는지 판단해요. | 분석 자료나 표를 확정할 때 확인 질문을 내요. |
| 6. 집필, `econ-write` | 서론, 기여, 결과 해석을 직접 써요. | 구조를 제안하고 비평해요. 그 밖의 문단은 초안을 써도 돼요. 내 핵심 문단은 바꿔 쓰지 않아요(`.claude/rules/econ-skills.md`). |
| 7. 마지막 점검, `/audit-reproducibility` | 어긋난 숫자와 어긋난 사양 설명을 고치거나 이유를 적어요. | 전체를 다시 돌리고, 본문의 숫자를 출력 파일과 대조해요. 원고의 사양 설명을 사양 카드와 대조하고, 목표 저널의 형식 한도(`scripts/check-submission-format.py`)를 세요. |

실행할 때마다 스크립트가 검증 표(verification table)를 새로 써요. 검증 표에는 들어간 행과 나온 행, 결측 수 변화, 코드와 자료의 지문(hash)이 남아요. 단계마다 자세한 순서는 [사용설명서.md](../사용설명서.md) 4절에 있어요.

## 5. 설치하기

### 준비물

| 도구 | 쓰는 곳 | 필요한가요 |
| --- | --- | --- |
| Claude Code | 모든 작업 | 필수예요. Claude 유료 요금제, 조직 계정, API 키 중 하나가 필요해요. |
| Git (Windows는 Git for Windows) | 저장소 내려받기, 커밋(commit) | 필수예요. |
| Python 3.9 이상 | 훅(hook), 저장소 검사(backtest), 품질 점수 | 필수예요. |
| GitHub CLI(`gh`) | 비공개 저장소 만들기, 풀 리퀘스트(pull request, PR) | 있으면 좋아요. |
| R, Stata | 그 언어로 분석할 때 | 필요할 때만 설치해요. |
| XeLaTeX(MiKTeX 또는 TeX Live) | LaTeX로 논문을 쓸 때 | 필요할 때만 설치해요. |

### 설치 순서

명령은 Git Bash에서 실행하세요. macOS와 Linux에서는 기본 터미널을 쓰면 돼요. `my-research`는 원하는 영문 이름으로 바꾸세요.

```bash
git clone https://github.com/hecksin-byte/santanna-kang-workflow-lab.git my-research
cd my-research
git remote rename origin lab
gh repo create my-research --private --source . --remote origin --push
./scripts/validate-setup.sh
./scripts/install-hooks.sh
./scripts/backtest.sh
```

- **포크(fork) 대신 비공개 저장소를 새로 만들어요.** 이 배포본은 공개 저장소라서, 포크하면 내 포크도 공개돼요. 위 명령은 내 계정에 비공개 저장소를 만들어 올려요.
- **`validate-setup.sh`는 빠진 도구를 알려 줘요.** XeLaTeX나 Quarto가 없으면 `✗ NOT FOUND`가 나와요. LaTeX나 Quarto를 쓰지 않으면 그 두 줄은 넘어가고, Claude Code, Git, Python 3가 통과했는지만 보세요.
- **`install-hooks.sh`는 커밋할 때마다 저장소 검사가 돌게 해요.** 저장소를 새로 내려받을 때마다 한 번 실행하세요.
- **`backtest.sh`의 마지막 줄에 `BACKTEST PASSED`가 나오면 준비가 끝난 거예요.** 몇 분 걸릴 수 있어요.

Windows에서는 `python3` 명령이 Microsoft Store로 연결될 수 있어요. 그러면 위험한 명령을 막는 훅이 작동하지 않아요. 확인하고 고치는 방법은 [시작하기.md](../시작하기.md) 3-2절에 있어요.

### 첫 세션 시작하기

저장소 폴더에서 Claude Code를 열고 이렇게 말해 보세요.

> 새 논문을 시작할게. 폴더 이름은 ○○, 제목은 ○○, 목표 저널은 ○○, 언어는 영어야. 연구질문 메모부터 시작하고(`sk-rq-memo`), 가벼운 판과 전체 판 가운데 무엇으로 할지 물어봐 줘.

Claude가 한국어로 답하게 하려면 내 PC의 `~/.claude/CLAUDE.md`에 한 줄을 적어 두세요. 방법은 [시작하기.md](../시작하기.md) 3-4절에 있어요.

## 6. 원자료 다루기

- 원자료는 `data/raw/`에 두세요. 이 폴더는 git에 올라가지 않아요.
- 개인정보가 있거나 이용 약정이 있는 자료는 `data/restricted/`에 두세요. 이 폴더도 git에 올라가지 않아요.
- Claude가 자료를 아예 읽지 못하게 하려면 [TROUBLESHOOTING.md](../TROUBLESHOOTING.md)의 "Keep restricted data off the model" 절을 따르세요.
- 내 저장소는 비공개로 두고, 비공개라도 원자료는 커밋하지 마세요.

## 7. 따로 준비해야 하는 기능

이 배포본만으로 0~5단계(메모부터 질문 점검까지)는 모두 쓸 수 있어요. 아래 기능은 따로 준비해야 해요.

- **`econ-write`, `econ-review`**: 다른 사람이 만든 스킬이라 저장소에 넣지 않았어요. 6단계 집필과 깊은 진단에 쓰려면 직접 설치하세요. 설치 주소와 라이선스(license)는 [사용설명서.md](../사용설명서.md) 10절에 있어요.
- **`paperhumanwrite`, `termhumanwrite`**: 저장소에 들어 있어요. 영어 원고가 기본이고, 한국어 원고는 한국어 점검으로 바꿔서 해요. 다른 모델 두 개에게 검토받는 단계는 내가 쓸 수 있는 모델로 바꿔서 쓰세요.
- **`korhumanwrite`**: 저장소에 들어 있어요. 완성된 한국어 글의 AI 문체를 점검하고, 고칠 곳을 표로 보여 준 뒤 승인한 것만 고쳐요. `/korhumanwrite`를 입력할 때만 작동해요. 규칙 문서 2개의 출처는 각 문서 끝에 있어요.
- **`ko-bunyeoktu`**: 저장소에 들어 있어요. 한국어 문장에서 번역투를 찾아 규칙 번호와 출처 쪽수를 대고 고친 문장을 제시해요. 승인한 문장만 고쳐요. `korhumanwrite`도 이 스킬의 규칙 문서를 써요.
- **Codex**: 같은 폴더를 Codex에서 열어도 이 워크플로를 쓸 수 있어요. 준비와 스킬 호출 방법은 [CODEX.md](../CODEX.md)에 있어요.
- **`paper-flow-map`**: 논문 흐름 지도를 Claude 아티팩트(artifact) 페이지로 게시해요. 아티팩트를 게시할 수 있는 환경에서만 작동해요.
- **`econ-paper-prefs`**: 저장소에 들어 있어요. 논문 본문·초록의 언어와 두 언어 초록 규칙이에요. Claude가 알아서 읽어요.
- **`CCC`, `CCCX`**: 저장소에 들어 있어요. `/CCC`는 GPT Astra와 단계마다 논의하며 일하거나 결과물 하나를 검토받을 때 써요. `/CCCX`는 결정이 걸린 큰 판단을 세 모델(GPT Astra, Claude Opus, Gemini Neon)의 독립 의견과 교차 검토로 정할 때 써요. `CCC`에는 Codex CLI가, `CCCX`에는 Codex CLI, Claude Code CLI, Antigravity CLI(`agy`)가 필요해요. 각 회사의 약관은 [README.md](../README.md#provider-terms-for-ccc-and-cccx)의 "Provider terms for CCC and CCCX"에 있어요.
- 배포본을 만든 사람의 `gpt-review`는 넣지 않았어요. `CCC`와 하는 일이 겹쳐서 하나만 남겼어요.

저장소 검사(`./scripts/backtest.sh`)의 마지막 "personal-skills drift"는 스킬이 아니라 검사 단계의 이름이에요. 이 단계는 저장소에 든 개인 스킬 사본 8개가 배포본을 만든 사람의 PC(`~/.claude/skills/`)에 있는 원본과 같은지 비교해요. 원본은 그 PC에만 있어서, 다른 PC와 GitHub의 자동 검사에서는 "skipped" 한 줄을 찍고 넘어가요. 내 PC에서는 신경 쓰지 않아도 돼요.

## 8. 기록이 남는 곳

| 기록 | 위치 |
| --- | --- |
| 연구질문 메모 | `quality_reports/papers/<논문>/rq-memo.md` |
| 단계 기록부(step log) | `quality_reports/papers/<논문>/step-log.md` |
| 사양 카드 | `quality_reports/papers/<논문>/spec-cards/<표>.md` |
| 사양 기록부(specification ledger) | `quality_reports/spec-ledger.md` |
| 검증 표 | `output/<논문>/verification/` |
| 원자료의 값(추적 행 등) | `output/<논문>/local/` (git에 올라가지 않아요) |

## 9. 아직 확인하지 못한 것

- 실제 자료로 연습 운행(practice run)을 한 번 해 봤어요(2026-11-29). 답을 아는 이전 분석의 표 하나를 다시 만들고, 일부러 심은 병합·결측 오류를 관문(gate)이 잡는지 시험했어요.
- "회귀 돌려줘" 같은 말에 단계 스킬이 실제로 불리는지는 아직 시험하지 않았어요.
- 흐름 지도의 "단계 기록" 절은 빈 양식으로만 점검했어요.

쓰면서 고칠 곳이 더 나올 수 있어요.

## 10. 배포본이 바뀌면 받기

```bash
git pull lab main
```

내가 고친 파일과 배포본이 고친 파일이 겹치면 git이 충돌(conflict)을 알려 줘요. 그때는 Claude에게 "lab에서 받은 변경과 충돌을 정리해 줘"라고 말하세요.

## 11. 출처와 라이선스

이 저장소는 Pedro Sant'Anna 교수의 Claude Code 템플릿 [`pedrohcgs/claude-code-my-workflow`](https://github.com/pedrohcgs/claude-code-my-workflow)를 바탕으로 만들었어요. 개발 저장소에서 개인 연구 자료를 빼고 만든 배포본이라, 개발 과정의 커밋 기록은 들어 있지 않아요.

- 라이선스: MIT 라이선스(MIT License)예요. 원문은 [LICENSE](../LICENSE)에 있어요.
- 원본 템플릿의 영어 설명: [README.md](../README.md)
- 도구 전체 목록과 투고 전 검토 순서: [paper-workflow-howto.md](../quality_reports/paper-workflow-howto.md)
