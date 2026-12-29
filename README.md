# Claude Skills

GO9ME's personal repository for reusable Claude Skills, Claude Code commands, prompts, and agent harness templates.

## Repository Map

| Path | Purpose |
| --- | --- |
| `skills/` | Reusable skill packages |
| `claude-commands/` | Claude Code command prompts |
| `prompts/` | Long reusable prompts |
| `templates/` | Templates for new skills, commands, and harness files |
| `scripts/` | Validation and packaging utilities |
| `docs/` | Maintenance guides |
| `examples/` | Example requests and outputs |
| `sources/` | Lists of posts already reviewed for a skill |
| `.claude-plugin/` | Plugin marketplace definition |

## Quick Start

### Use a Claude Code command

```bash
mkdir -p /path/to/project/.claude/commands
cp claude-commands/setup-harness.md /path/to/project/.claude/commands/setup-harness.md
```

Then run in Claude Code:

```text
/setup-harness
```

### Validate skills

```bash
python scripts/validate_skill_structure.py skills
```

### Package a skill

```bash
python scripts/package_skill.py skills/harness-architect
```

### Install `consistent-ui` as a plugin

Looks up real sites that fit the project type (through [designrefs.com](https://designrefs.com/)), keeps every page of a web UI on one set of tokens and components, then checks the result for emoji icons, broken buttons and fonts, and drifting sizes. Run in Claude Code on any computer:

```text
/plugin marketplace add sgustjd2/claude-skills
/plugin install consistent-ui@sgustjd2-skills
```

Get a newer version with `/plugin marketplace update sgustjd2-skills`, then `/plugin update consistent-ui@sgustjd2-skills`, and restart Claude Code. To get new versions automatically, open `/plugin`, choose Marketplaces, `sgustjd2-skills`, and enable auto-update (once per computer). The rules come from public design channels listed in [sources.md](skills/consistent-ui/references/sources.md); `scripts/design_sources.py` finds their new posts.

### Set up `site-lookup` on another computer

Mac, Linux, or Windows. Needs `git`, Python 3, [uv](https://docs.astral.sh/uv/), Node.js 20.19+, Google Chrome, and a signed-in Claude Code. Linux also needs `bubblewrap` and `socat`.

```bash
git clone https://github.com/sgustjd2/claude-skills.git
python3 claude-skills/skills/site-lookup/scripts/install.py
```

On Windows, use `python` instead of `python3`. [ego lite](https://lite.ego.app/) (Mac and Windows) is optional but recommended: with it, Claude Code explores the site itself and no second AI runs. Without it, the skill uses `reverse-api-engineer`, which costs up to $0.50 of Claude usage per lookup; Windows has no sandbox for that, so it needs your approval each time (`--no-sandbox`). To update, run `git pull` and then `install.py` again. See the [security review](skills/site-lookup/references/security-review.md).

#### Install with a prompt

Paste this into Claude Code on the other computer.

```text
# 목표
이 컴퓨터에 전역 스킬 site-lookup을 설치하고, 동작하는지 확인해줘.
설명과 보고는 모두 한국어로 해줘.

# 배경
- 저장소: https://github.com/sgustjd2/claude-skills (내 공개 저장소, main 브랜치)
- 스킬 위치: skills/site-lookup
- 하는 일: 공식 API가 없는 사이트의 공개 데이터를 조회하고, 다시 쓸 파이썬 코드로 남긴다.
- 내부 도구: reverse-api-engineer 0.20.0. 보안 점검을 마친 버전이며 requirements.lock에 해시로 고정돼 있다.

# 순서
1. 환경 확인
   - 운영체제를 확인한다. Windows면 아래 명령의 python3을 python으로 바꾸고, ~는 사용자 폴더의 전체 경로로 바꾼다.
   - 다음이 있는지 확인한다: git, python3, uv, Node.js 20.19 이상, npx, Google Chrome, 로그인된 Claude Code
   - Linux나 WSL이면 bubblewrap(bwrap)과 socat도 확인한다. WSL이면 Chrome도 WSL 안에 있어야 한다.
   - Mac이나 Windows면 ego-browser 명령(ego lite 브라우저)이 있는지도 확인한다. 선택 사항이지만, 있으면 조회할 때 별도 AI 비용이 들지 않는다.
   - 없는 것은 목록과 설치 명령을 보여 주고, 내 승인을 받은 뒤에만 설치한다.

2. 저장소 받기
   - 홈 폴더 아래 claude-skills에 clone한다.
   - 이미 있으면 원격 주소가 위 저장소인지 확인하고 git pull --ff-only를 한다. 커밋하지 않은 변경이 있으면 건드리지 말고 알려준다.

3. 설치 전 검토
   - skills/site-lookup의 SKILL.md, references 폴더의 문서, scripts/install.py, scripts/lookup.py를 읽는다.
   - 외부로 데이터를 보내거나, 설명에 없는 파일을 고치는 코드가 있으면 멈추고 알려준다.
   - 현재 커밋과 설치 스크립트가 하는 일을 짧게 보고하고 내 승인을 받는다.

4. 설치
   - 저장소 폴더에서 실행: python3 skills/site-lookup/scripts/install.py

5. 확인 (비용 없음)
   - ~/.claude/skills/site-lookup/SKILL.md가 있는지 확인한다.
   - 실행: python3 ~/.claude/skills/site-lookup/scripts/lookup.py new "책 제목과 가격" "https://books.toscrape.com/" --dry-run
   - status가 ok이고 checks에 error가 없는지 확인한다. Windows가 아니면 sandbox도 ok여야 한다.
   - ANTHROPIC_API_KEY 관련 warn은 정상이다. Claude Code 로그인을 쓰기 때문이다.

6. 실제 조회 시험 (선택)
   - ego-browser가 있으면 references/ego-lite.md대로 https://books.toscrape.com/ 의 Travel 분류에 있는 모든 책의 제목, 가격, 재고 여부를 조회한다. 아래 세 줄은 건너뛴다.
   - 없으면 1회 최대 0.50달러 상당의 Claude 사용량이 든다고 알리고, 내가 승인하면 진행한다.
   - 5번 명령에서 --dry-run을 빼고, 목표를 "Travel 분류에 있는 모든 책의 제목, 가격, 재고 여부"로 바꿔 백그라운드로 실행한다.
   - Windows에는 샌드박스가 없어 AI가 내 계정 권한으로 명령을 실행한다. 이 위험을 알리고 내가 승인하면 --no-sandbox를 붙인다.
   - 책 11권이 나오면 성공이다.

# 지킬 것
- reverse-api-engineer를 최신판으로 올리거나 따로 설치하지 않는다.
- 해시 오류가 나면 검사를 끄거나 lock 파일을 고치지 말고 멈춘다.
- Mac·Linux에서는 샌드박스를 끄지 않는다. Windows에서 ego lite 없이 조회할 때는 매번 승인받는다.
- API 키를 넣어 우회하지 않는다.
- ~/.claude의 다른 스킬, 설정, CLAUDE.md는 건드리지 않는다.
- 같은 오류가 두 번 나면 반복하지 말고 오류 원문과 원인을 알려준다.

# 마지막 보고
- 설치 결과와 설치한 커밋
- 단계별 확인 결과. 하지 않은 것은 하지 않았다고 쓴다.
- 스킬 호출 예시 2개
- 새 세션을 열어야 스킬이 보일 수 있다는 안내
```

## Maintenance Rules

- Do not commit secrets.
- Do not commit generated zip files.
- Keep each skill small and focused.
- Put long reusable knowledge in `references/`.
- Put reusable output structures in `templates/`.
- Update docs when adding new categories.

<!-- claude-skills:skills-catalog:start -->

## Skills Catalog

| Skill | Description | Version | Default Agent | Supported Agents |
| --- | --- | --- | --- | --- |
| `consistent-ui` | Lock design tokens and shared components first, then build and verify UI so every page looks like one product. | `0.1.4` | `claude-code` | `claude-code` |
| `harness-architect` | Design project-specific AI coding agent harnesses. | `0.1.0` | `claude-code` | `claude-code`, `codex`, `gemini`, `cursor` |
| `pdf-report` | Write a body-only HTML fragment and get a styled A4 PDF report with page previews. | `0.1.0` | `claude-code` | `claude-code` |
| `site-lookup` | Look up public data on websites without an API, with ego lite, or a pinned reverse-api-engineer when it is missing. | `0.3.0` | `claude-code` | `claude-code` |

### Install Examples

```bash
claude-skills install consistent-ui . --agent claude-code
claude-skills install harness-architect . --agent claude-code
claude-skills install harness-architect . --agent codex
claude-skills install harness-architect . --agent gemini
claude-skills install harness-architect . --agent cursor
claude-skills install pdf-report . --agent claude-code
claude-skills install site-lookup . --agent claude-code
```

<!-- claude-skills:skills-catalog:end -->
