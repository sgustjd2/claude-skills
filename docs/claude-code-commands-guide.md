# Claude Code Commands Guide

이 저장소의 명령어를 프로젝트에서 사용하는 방법입니다.

## 명령어 복사하기

대상 프로젝트의 `.claude/commands/`로 원하는 명령어를 복사합니다.

```bash
mkdir -p /path/to/project/.claude/commands
cp claude-commands/setup-harness.md /path/to/project/.claude/commands/setup-harness.md
```

## /setup-harness 실행하기

Claude Code 안에서 실행합니다.

```text
/setup-harness
```

저장소를 먼저 분석하고, 스택과 명령어를 감지한 뒤, 계획을 보여주고, 명시적으로 요청할 때만 파일을 생성합니다.

## 하네스 검토하기

```text
/review-harness
```

`CLAUDE.md`, `.claude/rules`, `.claude/skills`, 설정, 훅, 문서에서 오래되거나 중복된 내용을 점검합니다.

## 하네스 업데이트하기

```text
/update-harness
```

반복되는 실수, 변경된 구조, 새 도구나 위험을 반영하되 가장 작은 파일만 수정합니다.
