# skills CLI (vercel-labs/skills)

> `skills`는 CLI입니다. 스킬 소스(GitHub, URL, 로컬 폴더)를 받습니다. `SKILL.md` 폴더를 찾습니다. 각 에이전트의 스킬 디렉터리에 설치합니다. 설치 내용을 lock 파일에 기록합니다.

Source: github.com/vercel-labs/skills @ `71e158f`

## In plain words

여러 AI 코딩 도구가 같은 '요령 카드(스킬)'를 쓸 수 있도록, 카드를 받아 와서 각 도구의 서랍에 넣어 주는 배달부입니다.

**요령 카드 배달부**

| Part | Is like |
|---|---|
| CLI 진입점 | 주문을 받는 창구. 어떤 일을 할지 듣고 담당자에게 넘깁니다 |
| 소스 파서 | 주소를 읽는 사람. '어디서 가져오라는 건지' 알아냅니다 |
| 가져오기 | 창고에 가서 상자를 통째로 들고 오는 사람 |
| 스킬 찾기 | 상자에서 진짜 카드(SKILL.md가 있는 폴더)만 골라내는 사람 |
| 설치기 | 카드를 공용 서랍에 한 장 넣고, 각 도구 서랍에는 '공용 서랍 보세요' 쪽지를 붙이는 사람 |
| Lock 파일 | 무엇을 어디서 받았는지 적어 두는 장부 |

## Components

| Component | Role | Where |
|---|---|---|
| **CLI 진입점** | 명령어를 읽고 담당 함수로 보낸다 | `bin/cli.mjs`, `src/cli.ts` |
| **add 명령** | 설치 한 번의 전체 순서를 지휘한다 | `src/commands/add/add.ts`, `src/commands/add/pipeline.ts` |
| **소스 파서** | 입력 문자열이 어떤 종류의 소스인지 판별한다 | `src/sources/parser.ts` |
| **가져오기 (git)** | 원격 저장소를 임시 폴더로 받아 온다 | `src/sources/git.ts`, `src/sources/` |
| **스킬 찾기** | 폴더에서 SKILL.md가 있는 스킬을 찾아낸다 | `src/skills/discovery.ts`, `src/skills/` |
| **설치기** | 정본에 쓰고 에이전트별 폴더에 링크한다 | `src/agents/installer.ts`, `src/agents/definitions.ts` |
| **Lock 파일** | 무엇을 어디서 설치했는지 기록한다 | `src/lock/local.ts`, `src/lock/global.ts` |

## Flows

- CLI 진입점 → add 명령: 소스 문자열과 옵션
- add 명령 → 소스 파서: 소스 문자열 → `ParsedSource`
- add 명령 → 가져오기 (git): URL과 ref → 임시 폴더 경로
- add 명령 → 스킬 찾기: 폴더 경로 → `Skill[]`
- add 명령 → 설치기: 선택된 스킬과 대상 에이전트
- add 명령 → Lock 파일: 스킬 이름, 소스, 해시

## Trace: skills add owner/repo

사용자가 `npx skills add owner/repo`를 실행한다. (예시) git 클론 경로를 따라간다. GitHub 소스는 먼저 blob 다운로드를 시도하며, 그 경로는 이 투어에서 다루지 않는다.

1. **명령 분기** (CLI 진입점) — `parseAddOptions(restArgs)`가 소스와 옵션, 오류를 분리합니다. 오류가 있으면 `runAdd`를 호출하지 않고 종료 코드 1을 설정합니다. JSON 모드에서는 stdout에 `[]`를 출력해 파싱 가능한 출력을 유지합니다. `src/cli.ts:326`
2. **소스 파싱** (소스 파서) — `parseAddSource(effectiveSource)`의 결과가 `parsed`이며 이후 모든 분기가 `parsed.type`을 봅니다. `src/commands/add/add.ts:339`
3. **저장소 받기** (가져오기 (git)) — `resolveSkills`는 타입별로 분기합니다. blob 설치가 안 되면 `cloneRepo(parsed.url, parsed.ref)`로 떨어집니다. `src/commands/add/pipeline.ts:401`
4. **스킬 찾기와 고르기** (스킬 찾기) — 먼저 얕게 찾고, 결과가 없으면 `fullDepth: true`로 다시 찾습니다. `--skill` 선택자는 glob을 허용합니다. `src/commands/add/pipeline.ts:313` `src/commands/add/add.ts:479`
5. **설치** (설치기) — `installToTargets`가 스킬 × 대상 이중 루프를 돌며 `placement.skip`으로 대상을 거릅니다. 각 설치는 `installForAgent`의 정본 쓰기 → 심볼릭 링크 → 실패 시 복사 순서를 따릅니다. `src/commands/add/add.ts:737` `src/agents/installer.ts:437`
6. **기록과 정리** (Lock 파일) — 전역 설치는 `recordGlobalLock`, 프로젝트 설치는 `recordProjectLock` → `addSkillToLocalLock`을 탑니다. 마지막에 `cleanup(tempDir)`. `src/commands/add/add.ts:801` `src/commands/add/add.ts:944`

## Remember

- 스킬의 단위는 `SKILL.md`를 가진 디렉터리입니다.
- 기본 설치는 복사가 아닙니다. 정본 `.agents/skills`에 한 번 쓰고 에이전트 폴더에는 심볼릭 링크를 겁니다.
- lock 파일이 두 종류입니다. 프로젝트는 `skills-lock.json`, 전역은 `.skill-lock.json`.

## Code map

| I want to… | Look at | Note |
|---|---|---|
| 새 하위 명령 추가 | `src/cli.ts`, `src/commands/` | `main()`의 switch에 분기를 더한다 |
| 새 에이전트(도구) 지원 추가 | `src/agents/definitions.ts` | `skillsDir`, `globalSkillsDir`, `detectInstalled`를 선언 |
| 소스 형식(URL 모양) 인식 바꾸기 | `src/sources/parser.ts` | 테스트: `tests/source-parser.test.ts` |
| 설치 방식(링크/복사) 바꾸기 | `src/agents/installer.ts` | `installForAgent` |
| SKILL.md 파싱과 탐색 규칙 | `src/skills/discovery.ts` | `parseSkillMd`, `findSkillDirs` |
| lock 파일 형식 | `src/lock/local.ts`, `src/lock/global.ts` |  |
| 오류 메시지 정의 | `src/diagnostics.ts` | 가장 많이 import되는 파일 |

## Behaviors

- **소스 없이 `skills install`** — 새로 추가하지 않고 `skills-lock.json`을 복원한다 `src/cli.ts:328`
- **심볼릭 링크 생성 실패** — 에이전트 폴더에 복사하고 `symlinkFailed: true`로 표시한다 `src/agents/installer.ts:445`
- **`copy` 모드** — 정본 디렉터리를 건너뛰고 에이전트 폴더에 직접 쓴다 `src/agents/installer.ts:414`
- **하위 명령에 `--help`** — 명령을 실행하지 않고 도움말만 출력한다 `src/cli.ts:287`
- **텔레메트리 전송 실패** — 조용히 무시한다. 의도된 설계다: CLI 동작을 막지 않는다 `src/utils/telemetry.ts:130`

## Invariants

- **소스 디렉터리 위에(또는 안에) 설치하지 않는다** — 대상 폴더를 비우는 과정에서 사용자의 원본 스킬이 삭제될 수 있다 `src/agents/installer.ts:402`
- **하위 경로는 저장소 밖으로 나갈 수 없다** — 경로 탈출(path traversal) 방지 `src/skills/discovery.ts:205`
- **git에 넘기는 URL은 옵션으로 해석될 수 없다** — 인자 주입 방지. 옵션 끝 표시 `--`를 항상 붙인다 `src/sources/git.ts:370`

## Cross-cutting concerns

- **오류 처리** — `diagnostics.SKILLS_*` 형태의 구조화된 진단을 던진다. 메시지 문자열을 직접 만들지 않는다 `src/skills/discovery.ts:207`
- **에이전트 안에서 실행될 때** — `isRunningInAgent()`가 참이면 배너와 로고를 출력하지 않는다 `src/cli.ts:271`

## Glossary

- **정본 디렉터리 (canonical)**: 스킬 실물이 한 번 저장되는 곳. 프로젝트는 `<cwd>/.agents/skills`, 전역은 `~/.agents/skills`
- **ParsedSource**: 소스 문자열을 해석한 결과. `type`이 local, github, well-known, download 등으로 갈린다
- **well-known 소스**: git 호스트가 아닌 일반 URL이 스킬 목록을 제공하는 방식

## Your first change

- Open first: `AGENTS.md`
- Open first: `src/cli.ts`
- Open first: `src/commands/add/add.ts`
- `pnpm dev add ./path/to/skills` — 빌드 없이 소스에서 CLI 실행 (`node src/cli.ts`)
- `pnpm test` — vitest 단위 테스트
- `pnpm type-check` — tsc 타입 검사
- Gotcha: `bin/cli.mjs`는 `dist/`를 import하므로 빌드 전에는 `pnpm dev`를 써야 한다
- Gotcha: 공개 API 스냅숏(`__snapshots__/tsnapi`)이 있어 export를 바꾸면 빌드가 실패할 수 있다 (추정: `api:update` 스크립트 이름에서)

## Assessment

| Lens | Status | Verdict |
|---|---|---|
| design | partial | add 흐름만 봄. 대화형 흐름(`add.ts`)과 재사용 단계(`pipeline.ts`)가 나뉘어 있고, 에이전트별 차이는 `definitions.ts` 선언으로 모여 있다. |
| bugs | partial | 추적한 git 클론 경로에서는 찾지 못함. 테스트는 실행하지 않았다. |
| gaps | not-checked | update·sync·remove 명령과 blob·well-known 경로를 읽지 않아 판단하지 않는다. |
| performance | partial | 측정하지 않음. 설치가 스킬 × 대상 수만큼 차례로 실행된다. |
| observability | partial | 오류는 구조화된 진단(`diagnostics.SKILLS_*`)으로 사용자에게 간다. 텔레메트리 실패는 의도적으로 삼킨다. 디버그 로그 수단은 확인하지 못했다. |
| amplification | partial | `runAdd`에 임시 폴더 정리 방식이 두 가지 섞여 있고, 같은 상수가 두 파일에 정의되어 있다. |

### [medium · amplification · likely] 임시 폴더 정리가 두 가지 방식으로 섞여 있다

- What: `runAdd`는 `finally`에서 `cleanup(tempDir)`를 부르는데, 같은 함수의 여러 종료 경로가 `cleanup(tempDir)`를 직접 또 부른다(파일 안에 호출 11곳). 직접 부르는 곳은 바로 뒤에 `emitJsonAndExit`처럼 프로세스를 끝내는 호출이 온다 (추정: 그래서 `finally`가 돌지 않는 경로). `src/commands/add/add.ts:420` `src/commands/add/add.ts:912` `src/commands/add/add.ts:941`
- Impact: 새 종료 경로를 더하는 사람이나 에이전트는 어느 방식을 따라야 하는지 코드만 보고 알 수 없다. 프로세스를 끝내는 경로에서 직접 호출을 빠뜨려도 실패하는 테스트가 없으면 임시 클론이 디스크에 남는다.
- Fix: 종료를 한 곳으로 모은다: 종료 코드와 메시지를 반환하고 `finally` 뒤에서 한 번만 exit. 또는 '정리 후 종료'를 함수 하나로 묶어 그 함수만 쓰게 한다.

### [low · amplification · confirmed] `AGENTS_DIR` 상수가 두 곳에 정의되어 있다

- What: `'.agents'`가 `src/utils/constants.ts`와 `src/lock/global.ts`에 각각 선언되어 있다. `src/utils/constants.ts:1` `src/lock/global.ts:7`
- Impact: 정본 디렉터리 이름을 바꿀 때 한쪽만 고치면 스킬은 새 위치에, 전역 lock 파일은 옛 위치에 쓰인다. 타입 검사는 통과한다.
- Fix: `global.ts`가 `utils/constants.ts`의 것을 import한다.

### [low · performance · suspected] 설치가 스킬 × 대상마다 차례로 실행된다

- What: `installToTargets`는 이중 `for` 루프 안에서 설치를 하나씩 `await`한다. `src/commands/add/pipeline.ts:529` `src/commands/add/pipeline.ts:569`
- Impact: 측정하지 않았다. 스킬 수십 개를 여러 에이전트에 `copy` 모드로 설치하면 시간이 곱으로 는다. 기본 모드는 대상마다 링크 하나라 영향이 작을 것이다 (추정). 같은 정본 폴더에 동시에 쓰지 않으려는 의도일 수 있다.
- Fix: 먼저 측정한다. 느리면 스킬 단위로만 병렬화하고 한 스킬 안의 대상은 차례로 둔다.

## Not read

- `src/commands/update/`, `src/commands/sync.ts`, `remove`, `find`, `init` 명령: 읽지 않음
- GitHub blob 설치 경로(`src/sources/blob.ts`)와 well-known 소스(`src/sources/wellknown.ts`): 존재만 확인
- `src/security/`, `src/api/`, 텔레메트리: 읽지 않음
- `add.ts`의 대화형 프롬프트 구간(약 500~730줄): 훑어봄
