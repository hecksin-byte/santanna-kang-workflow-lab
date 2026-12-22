# Claude와 Codex에서 Sant’Anna-Kang Workflow 사용하기

두 프로그램에서 **같은 Git 작업 폴더**를 연다. 기존 Claude 명령은 그대로 쓴다. Codex에서는 새 대화에서 한국어로 작업을 요청하거나 `$sk-rq-memo`처럼 스킬을 지정한다. 이 저장소의 [공통 지침](CLAUDE.md)과 [분석 절차](.claude/rules/staged-analysis.md)가 두 프로그램에 모두 적용된다. [AGENTS.md](AGENTS.md)는 Codex에서 도구 이름과 실행 방식을 연결한다.

## 처음 사용할 때

1. 프로젝트 루트에서 `python scripts/sync-codex.py --check`를 실행한다. 검사와 시험에는 Python 3.11 이상을 권장한다. Windows에서 Git이 심볼릭 링크를 일반 파일로 꺼냈으면 링크를 만들 수 있는 환경에서 `git clone -c core.symlinks=true <저장소-주소> <새-폴더>`로 새 사본을 만든다. 기존 폴더의 로컬 작업은 보존한다.
2. Codex에서 이 저장소를 열고 프로젝트 지침과 스킬 목록을 확인한다. 새 훅이나 변경된 훅은 Codex의 **설정 → Hooks** 또는 CLI의 `/hooks`에서 내용을 검토한다. 신뢰한 훅만 실행된다. 실행 명령은 [.codex/hooks.json](.codex/hooks.json), 변환 코드는 [codex-hook.py](scripts/codex-hook.py)에 있다. 등록 명령은 프로젝트 루트를 찾을 때 Git을 사용한다. Windows에서는 Python과 PowerShell, 다른 환경에서는 python3과 셸을 사용한다.
3. 별도 설치가 필요한 프로그램과 개인 스킬은 [사용설명서 10절](사용설명서.md)을 따른다. Codex가 Claude의 권한 목록, 모델 선택, 알림음, 상태 표시줄을 가져오지는 않는다. 이 저장소에서 Codex는 논문 흐름 지도 작성과 검사까지 맡고 Claude가 게시한다. 독립 검토를 요청하면 각 검토자의 인증과 자료 전송 범위를 먼저 확인한다.

## 연구 이어서 하기

| 작업 | Claude Code | Codex |
|---|---|---|
| 연구질문 메모와 진행 확인 | `/sk-rq-memo` | `$sk-rq-memo` |
| 자료 읽기와 표본 구축 | `/sk-sample-step` | `$sk-sample-step` |
| 사양 카드 및 추정 | `/sk-spec-card` | `$sk-spec-card` |
| 자료와 표의 질문 점검 | `/sk-question-check` | `$sk-question-check` |
| 재현성 감사 | `/audit-reproducibility` | `$audit-reproducibility` |

새 논문은 사용자가 연구질문 메모를 먼저 쓴다. 기존 논문은 메모와 선행 작업 유무에 따라 [적용 범위](.claude/rules/staged-analysis.md#scope)를 확인한다. 다른 프로그램으로 이어갈 때는 논문 폴더 이름을 주고 마지막 미완료 단계부터 확인하도록 요청한다. 연구 기록은 `quality_reports/papers/<논문>/` 및 기존 스킬이 지정한 위치를 그대로 쓴다. 같은 기록은 한 번에 한 세션에서만 수정한다.

사용자 예상과 해석을 AI가 대신 쓰면 해당 단계를 통과할 수 없다. 승인 직전과 실행 직전의 코드·입력 해시, 명령, 실행 기록은 [승인 규칙](.claude/rules/staged-analysis.md#approval)을 따른다. 승인 범위는 두 프로그램 모두 지침과 장부로 판단한다. 자동 훅은 Git 명령, 기기별 경로, 변경된 수치의 출처, 세션 인계 등을 점검한다. 모든 분석 실행을 운영체제 수준에서 차단하는 기능은 없다.

## 한쪽에서 수정할 때

| 바꿀 내용 | 양쪽에서 편집하는 원본 | 반영 방법 |
|---|---|---|
| 프로젝트 공통 지침과 논문 상태 | `CLAUDE.md` | 양쪽이 읽는다. Codex 전용 도구 연결은 `AGENTS.md`에 둔다. |
| 연구 규칙과 스킬, 참고자료 | `.claude/rules`, `.claude/skills`, `.claude/references` | `.agents/` 아래의 같은 이름은 같은 폴더를 가리킨다. |
| 전문 에이전트의 업무 지침 | `.claude/agents/*.md` | Codex 역할이 해당 파일을 읽는다. 역할 추가, 이름, 설명, 도구, 추론 강도 변경은 아래 등록 절차를 거친다. |
| 자동 점검 코드 | `.claude/hooks/*.py` | 양쪽에서 같은 코드를 실행한다. 이벤트 등록과 실행 시간 변경은 `.claude/settings.json`에서 한다. |
| 개인 스킬 사본 | 개인 원본 | 기존 `scripts/sync-personal-skills.py` 절차로 저장소 사본을 갱신하면 양쪽에 반영된다. |
| 논문별 기록과 결과 | 기존 논문 폴더 | 같은 작업 폴더에서 공유한다. Git에 올리지 않는 원자료와 기록은 다른 PC로 전송되지 않는다. |

스킬 본문과 규칙은 별도로 복사하지 않는다. Git에는 `.claude/` 원본을 추가한다. 이미 열려 있는 대화가 이전 지침을 기억하면 새 세션에서 다시 읽는다. 서로 다른 브랜치나 PC에는 Git 병합과 갱신이 필요하다. 심볼릭 링크는 동시 편집 충돌을 막거나 지난 버전을 복구하지 않는다.

### 에이전트와 훅 등록을 바꿀 때

양쪽 모두 공통 원본을 수정한 뒤 프로젝트 루트에서 다음 명령을 실행한다.

```text
python scripts/sync-codex.py --apply
python scripts/sync-codex.py --check
python scripts/test-codex-workflow.py
```

변경된 `.codex/agents/*.toml`과 `.codex/hooks.json`은 원본과 함께 커밋한다. 새 파일이 로컬 Git 제외 설정에 가려지면 해당 파일만 확인해 추가한다. 생성 파일에 별도 편집이 있거나 원본에서 역할이 삭제되면 동기화가 중단된다. 변경을 대조하고 필요한 내용을 원본에 옮긴 뒤 다시 실행한다. 지원하지 않는 새 이벤트는 변환 방식을 정한 뒤 추가한다. GitHub 검사에서는 연결이 끊기거나 등록 내용이 원본과 다르면 실패한다.

저장소의 Git 훅을 설치한 환경에서는 에이전트와 훅 등록을 바꿀 때 커밋 전에도 일치 여부를 검사한다. GitHub Actions가 켜진 저장소에서는 PR에서도 시험한다. 시험은 임시 폴더에서 양쪽 편집과 충돌을 검사하고 가상 입력으로 훅을 호출한다. 실제 모델의 판단, 신뢰 승인, 외부 심사 서비스는 시험 범위에서 제외한다.
