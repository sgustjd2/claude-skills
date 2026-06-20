# Repository Guide

이 저장소를 유지보수하기 위한 안내 문서입니다.

## 저장소 목적

재사용 가능한 Claude Skill, Claude Code 명령어, 긴 프롬프트, 에이전트 하네스 템플릿, 검증/패키징 스크립트를 한곳에서 관리합니다.

## 폴더 맵

| 경로 | 용도 |
| --- | --- |
| `skills/` | 재사용 가능한 스킬 패키지 |
| `claude-commands/` | Claude Code 명령어 프롬프트 |
| `prompts/` | 길고 재사용 가능한 프롬프트 |
| `templates/` | 스킬·명령어·하네스 파일 템플릿 |
| `scripts/` | 검증 및 패키징 유틸리티 |
| `docs/` | 유지보수 가이드 |
| `examples/` | 예시 요청과 결과 |

## 새 스킬 추가하기

1. `templates/skill/SKILL.md.template`을 복사해 `skills/<name>/SKILL.md`로 만듭니다.
2. 스킬 이름은 소문자와 하이픈만 사용하고, 폴더명과 프론트매터 `name`을 일치시킵니다.
3. 긴 지식은 `references/`로, 재사용 템플릿은 `assets/templates/`로 분리합니다.
4. 검증을 실행합니다.

## 새 Claude 명령어 추가하기

1. `templates/claude-command/command.md.template`을 복사합니다.
2. `claude-commands/<command>.md`로 저장합니다.
3. 사용법을 `docs/claude-code-commands-guide.md`에 반영합니다.

## 검증하기

```bash
python scripts/validate_skill_structure.py skills
```

## 패키징하기

```bash
python scripts/package_skill.py skills/harness-architect
```

생성된 zip은 절대 커밋하지 않습니다.
