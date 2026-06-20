# Scripts

검증과 패키징 유틸리티를 보관합니다. Python 표준 라이브러리만 사용합니다.

## validate_skill_structure.py

스킬 디렉터리 구조를 검증합니다.

```bash
python scripts/validate_skill_structure.py skills
```

- 각 스킬에 `SKILL.md`가 있는지
- 프론트매터가 YAML로 시작하고 `name`, `description`을 포함하는지
- 폴더명과 `name`이 일치하고 소문자·하이픈 규칙을 따르는지
- 긴 `SKILL.md`나 커밋된 zip 파일이 있으면 경고

오류가 있으면 0이 아닌 코드로 종료합니다.

## package_skill.py

스킬 하나를 검증한 뒤 zip으로 패키징합니다.

```bash
python scripts/package_skill.py skills/harness-architect
python scripts/package_skill.py skills/harness-architect ./dist
```

- 기본 출력은 `dist/<name>.zip`
- 캐시, `.DS_Store`, 로그, 기존 zip은 제외
- 검증 실패 시 패키징하지 않고 0이 아닌 코드로 종료

생성된 zip은 `.gitignore`로 무시되며 커밋하지 않습니다.
