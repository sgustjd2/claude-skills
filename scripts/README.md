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

## update_readme.py

`skills/*/skill.json`을 스캔해 README의 관리 구간(Skills Catalog)을 재생성합니다.

```bash
python scripts/update_readme.py
```

README가 최신인지 확인만 합니다 (CI나 커밋 전에 사용).

```bash
python scripts/update_readme.py --check
```

매니페스트에 문제가 있으면 실패시키는 엄격 모드:

```bash
python scripts/update_readme.py --strict
```

- 관리 마커 밖의 내용은 보존합니다.
- 마커가 없으면 README 끝에 구간을 추가합니다.
- `--check`에서 변경이 필요하면 0이 아닌 코드로 종료합니다.

자세한 내용은 `docs/readme-automation.md`를 참고하세요.
