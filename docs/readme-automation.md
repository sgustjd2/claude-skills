# README Automation

루트 `README.md`의 Skills Catalog 구간은 `skills/*/skill.json`에서 자동 생성됩니다.

관리 구간은 직접 편집하지 않습니다. 아래 마커 사이의 내용은 스크립트가 덮어씁니다.

```md
<!-- claude-skills:skills-catalog:start -->
<!-- claude-skills:skills-catalog:end -->
```

## 갱신하기

```bash
python scripts/update_readme.py
```

## 확인하기 (CI / 커밋 전)

```bash
python scripts/update_readme.py --check
```

`--check`는 파일을 쓰지 않고, README가 최신이면 0, 변경이 필요하면 0이 아닌 코드로 종료합니다.

## 엄격 모드

```bash
python scripts/update_readme.py --strict
```

매니페스트에 빠진 필드나 파싱 오류가 있으면 실패합니다.

## 스킬을 추가/수정/삭제할 때

1. `skills/<skill-name>/` 아래 파일을 수정합니다.
2. `skills/<skill-name>/skill.json`이 정확한지 확인합니다.
3. `python scripts/update_readme.py`를 실행합니다.
4. 검증 스크립트를 실행합니다.
5. 스킬 변경과 README 갱신을 함께 커밋합니다.

## skill.json 형식

```json
{
  "name": "harness-architect",
  "description": "Design project-specific AI coding agent harnesses.",
  "version": "0.1.0",
  "default_agent": "claude-code",
  "agents": {
    "claude-code": { "description": "...", "files": [] },
    "codex": { "description": "...", "files": [] }
  }
}
```

선택 필드 처리:

- `version` 누락 → `unknown`
- `default_agent` 누락 → 루트 `manifest.json`의 기본 agent, 없으면 `unknown`
- `agents` 누락 → 표시 없음 + 경고
- `description` 누락 → 빈 문자열 + 경고

경고는 `--strict`가 아니면 실패시키지 않습니다.
