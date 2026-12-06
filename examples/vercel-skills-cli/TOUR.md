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

## Stack

| Technology | What it is | Used here for | Concepts |
|---|---|---|---|
| **Node.js + TypeScript** | JavaScript를 서버·터미널에서 실행하는 프로그램(Node.js)과, 타입을 붙인 JavaScript(TypeScript)입니다. | CLI 전체가 TypeScript로 쓰였고 Node.js 22.20 이상에서 돕니다. `package.json:160` | ES 모듈, async/await, npx |
| **git CLI** | 코드 저장소를 내려받고 버전을 관리하는 명령줄 도구입니다. | 원격 저장소를 히스토리 없이(`--depth 1`) 임시 폴더로 받습니다. `src/sources/git.ts:371` | 얕은 클론(shallow clone), ref(브랜치·태그) |
| **심볼릭 링크** | 다른 파일이나 폴더의 경로를 가리키는 작은 파일입니다. 바로가기와 비슷합니다. | 스킬 정본은 한 곳에만 두고, 에이전트별 폴더에는 정본을 가리키는 링크를 겁니다. `src/agents/installer.ts:314` | 상대 경로 링크, Windows junction, 링크 실패 시 대체 |
| **Lock 파일** | 무엇을 어디서 설치했는지 적어 두는 기록 파일입니다. 같은 구성을 다시 만들 때 씁니다. | 프로젝트 설치는 `skills-lock.json`에, 전역 설치는 `.skill-lock.json`에 기록합니다. `src/lock/local.ts:14` | 재현 가능한 설치, 프로젝트 범위와 전역 범위 |
| **nostics** | 오류를 코드가 붙은 '진단'으로 정의하는 라이브러리입니다. (이름과 import로 판단했습니다. 라이브러리 문서는 읽지 않았습니다.) | 사용자에게 보이는 오류를 `diagnostics.SKILLS_*` 형태로 한 파일에 정의합니다. `src/diagnostics.ts:2` | 오류 코드 |

### Decision: 여러 에이전트 도구에 같은 스킬을 어떻게 둘 것인가?

- Chosen: 정본을 `.agents/skills`에 한 번 쓰고, 각 에이전트 폴더에는 심볼릭 링크를 겁니다. `src/agents/installer.ts:443`
- Why (inferred): 정본 하나만 바꾸면 모든 도구에 반영되고, 사본이 서로 달라지지 않습니다. 
- Alternative: **에이전트 폴더마다 복사** — 링크를 못 만드는 환경에서도 동작합니다. 대신 사본이 여러 벌이라 한 곳만 고치면 서로 달라집니다. 이 CLI도 `copy` 모드로 지원합니다.
- Alternative: **모든 도구가 한 폴더만 읽게 하기** — 링크도 복사도 필요 없습니다. 대신 각 도구가 그 폴더를 읽어야 하므로 CLI가 정할 수 없습니다.
- Switch when: 심볼릭 링크를 만들 수 없는 환경이면 복사가 낫습니다. 코드도 링크가 실패하면 복사로 넘어갑니다.

### Decision: 원격 저장소의 스킬을 어떻게 가져올 것인가?

- Chosen: `git clone --depth 1`로 임시 폴더에 받고, 설치가 끝나면 지웁니다. `src/sources/git.ts:371`
- Why (inferred): 스킬 파일만 필요하고 히스토리는 필요 없습니다. git의 인증 설정을 그대로 씁니다. 
- Alternative: **압축 파일(tarball)이나 파일 단위 다운로드** — git이 없어도 되고 더 빠를 수 있습니다. 대신 호스팅 서비스마다 API와 인증을 따로 처리해야 합니다. 이 레포에도 GitHub용 blob 경로가 있으나 이 투어에서는 읽지 않았습니다.
- Switch when: 대상이 한 호스팅 서비스로 고정되고 git 설치를 요구하기 어려울 때.

### Decision: 설치한 스킬을 어떻게 기억할 것인가?

- Chosen: lock 파일에 출처를 기록합니다. 프로젝트용과 전역용 파일이 따로 있습니다. `src/cli.ts:327`
- Why (stated): `skills install`만 실행해도 lock 파일대로 복원할 수 있게 하려는 것입니다. 주석이 `npm install`과 같다고 적고 있습니다. `src/cli.ts:327`
- Alternative: **기록 없이 설치된 폴더를 훑기** — 파일이 하나 줄어듭니다. 대신 스킬이 어디서 왔는지 알 수 없어 복원과 업데이트를 못 합니다.
- Switch when: 스킬을 한 번 복사하고 다시 관리하지 않는 용도라면 기록이 필요 없습니다.

## Deep dive: 심볼릭 링크

`createSymlink`는 링크 폴더 기준 상대 경로로 링크를 만듭니다. Windows에서는 `junction` 타입을 쓰고, 이때는 절대 경로를 대상으로 씁니다. 호출부는 링크 실패를 `false`로 받고 `source.writeTo(agentDir)`로 복사한 뒤 `symlinkFailed: true`를 돌려줍니다.

**General knowledge (not from this repo)** — from memory, not checked against documentation

- **심볼릭 링크란**: 내용 대신 '다른 경로'를 담은 파일입니다. 프로그램이 링크를 열면 운영체제가 그 경로로 대신 데려갑니다. 원본은 하나이고, 링크는 몇 개든 만들 수 있습니다.
- **상대 경로 링크와 절대 경로 링크**: 링크에 담는 경로는 상대 경로일 수도, 절대 경로일 수도 있습니다. 상대 경로면 링크와 원본을 함께 옮겨도 링크가 유지됩니다. 절대 경로면 폴더를 옮길 때 링크가 끊어집니다.
- **Windows의 junction**: Windows에서 일반 심볼릭 링크를 만들려면 보통 관리자 권한이나 개발자 모드가 필요합니다. junction은 폴더 전용 링크이고 그런 권한 없이 만들 수 있습니다. junction의 대상은 절대 경로여야 합니다.
- **링크는 실패할 수 있다**: 파일 시스템이나 권한에 따라 링크 생성이 실패합니다. 원본을 지우면 링크는 남지만 가리키는 곳이 없습니다(끊어진 링크). 그래서 링크를 쓰는 프로그램은 실패했을 때의 길을 준비해야 합니다.

**In this repo**

- **정본에서 에이전트 폴더로 링크**: 정본 폴더(`canonicalDir`)를 쓴 다음, 에이전트 폴더(`agentDir`)에 정본을 가리키는 링크를 만듭니다. `src/agents/installer.ts:443`
- **상대 경로를 쓰고, Windows에서는 junction**: 위의 '상대 경로 링크'와 'junction'이 그대로 코드에 있습니다. Windows가 아니면 상대 경로를, Windows면 junction과 절대 경로를 씁니다. `src/agents/installer.ts:311` `src/agents/installer.ts:312`
- **실패하면 복사**: 링크 생성이 실패하면 같은 내용을 에이전트 폴더에 직접 쓰고, 결과에 `symlinkFailed: true`를 표시합니다. `src/agents/installer.ts:445`

**Pitfalls**

- 원본과 대상이 같은 폴더면 자기 자신을 덮어쓸 수 있습니다. 이 레포는 경로가 겹치면 설치를 건너뜁니다. `src/agents/installer.ts:402`
- 정본을 지우면 에이전트 폴더의 링크가 끊어집니다. remove 명령이 링크까지 정리하는지는 이 투어에서 읽지 않았습니다. 

**Check yourself**

- 스킬을 Claude Code와 OpenCode 두 곳에 설치했습니다. `SKILL.md`를 한 번 고치면 몇 곳이 바뀝니까? → 링크가 성공했다면 정본 한 곳만 고치면 됩니다. 두 폴더는 모두 정본을 가리킵니다. 링크가 실패해 복사로 넘어간 폴더는 따로 고쳐야 합니다.
- Windows에서는 왜 상대 경로를 쓰지 않습니까? → junction을 쓰기 때문입니다. junction의 대상은 절대 경로여야 합니다.
- 결과에 `symlinkFailed: true`가 있으면 무슨 뜻입니까? → 링크를 만들지 못해 에이전트 폴더에 사본을 썼다는 뜻입니다.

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
- For the user: 최종 사용자에게 바로 보이는 영향은 없습니다. 종료 경로 하나에서 정리가 빠지면, `skills add`를 실행할 때마다 임시 폴더에 저장소 사본이 남습니다. 사용자는 디스크가 줄어드는 까닭을 알 수 없습니다. (정리가 실제로 빠진 경로는 찾지 못했습니다.)
- Fix: 종료를 한 곳으로 모은다: 종료 코드와 메시지를 반환하고 `finally` 뒤에서 한 번만 exit. 또는 '정리 후 종료'를 함수 하나로 묶어 그 함수만 쓰게 한다.

### [low · amplification · confirmed] `AGENTS_DIR` 상수가 두 곳에 정의되어 있다

- What: `'.agents'`가 `src/utils/constants.ts`와 `src/lock/global.ts`에 각각 선언되어 있다. `src/utils/constants.ts:1` `src/lock/global.ts:7`
- Impact: 정본 디렉터리 이름을 바꿀 때 한쪽만 고치면 스킬은 새 위치에, 전역 lock 파일은 옛 위치에 쓰인다. 타입 검사는 통과한다.
- For the user: 지금은 영향이 없습니다. 누군가 폴더 이름을 한쪽만 바꾸면, 사용자가 전역으로 설치한 스킬이 `skills list`나 업데이트에서 보이지 않게 됩니다. 스킬 파일은 있는데 도구는 설치된 적이 없다고 말합니다.
- Fix: `global.ts`가 `utils/constants.ts`의 것을 import한다.

### [low · performance · suspected] 설치가 스킬 × 대상마다 차례로 실행된다

- What: `installToTargets`는 이중 `for` 루프 안에서 설치를 하나씩 `await`한다. `src/commands/add/pipeline.ts:529` `src/commands/add/pipeline.ts:569`
- Impact: 측정하지 않았다. 스킬 수십 개를 여러 에이전트에 `copy` 모드로 설치하면 시간이 곱으로 는다. 기본 모드는 대상마다 링크 하나라 영향이 작을 것이다 (추정). 같은 정본 폴더에 동시에 쓰지 않으려는 의도일 수 있다.
- For the user: 스킬 수십 개를 여러 도구에 복사 모드로 설치하는 사용자는 터미널에서 설치가 끝나기를 더 오래 기다립니다. 얼마나 더 기다리는지는 측정하지 않았습니다. 기본(링크) 모드 사용자는 거의 느끼지 못할 것입니다.
- Fix: 먼저 측정한다. 느리면 스킬 단위로만 병렬화하고 한 스킬 안의 대상은 차례로 둔다.

## Not read

- `src/commands/update/`, `src/commands/sync.ts`, `remove`, `find`, `init` 명령: 읽지 않음
- GitHub blob 설치 경로(`src/sources/blob.ts`)와 well-known 소스(`src/sources/wellknown.ts`): 존재만 확인
- `src/security/`, `src/api/`, 텔레메트리: 읽지 않음
- `add.ts`의 대화형 프롬프트 구간(약 500~730줄): 훑어봄
