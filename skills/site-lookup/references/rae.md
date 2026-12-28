# rae로 코드 만들기

`reverse-api-engineer`(rae)가 별도 Chrome과 별도 AI로 사이트를 둘러보고 코드를 쓴다. `lookup.py`가 샌드박스(Windows 제외), 로그인 없는 브라우저, 비용 상한을 강제하고 API 키를 빼고 실행한다.

1. **미리 점검한다.** `error`가 있으면 고친다. API 키 `warn`은 정상이다(Claude Code 로그인을 쓴다).
   ```bash
   python3 scripts/lookup.py new "<원하는 데이터>" "<시작 주소>" --dry-run
   ```
2. **조회한다.** 몇 분 걸리므로 백그라운드로 실행한다. 목표는 클릭 순서가 아니라 데이터로 쓴다: "채용 공고의 제목, 지역, 팀을 다음 쪽까지".
   ```bash
   python3 scripts/lookup.py new "<원하는 데이터>" "<시작 주소>"
   ```
3. 결과 JSON의 `status`, `warnings`, `report`(가져온 수, 예시 3건)를 확인하고 SKILL.md 4번으로 돌아간다. 코드는 `script_path`에 있다.

## Windows

Windows에는 샌드박스가 없다. 새 조회에서는 AI가 사용자 계정 권한으로 명령을 승인 없이 실행하므로, 사이트에 숨은 지시문에 속으면 사용자의 파일까지 위험하다.

- 2번 전에 이 위험과 조회할 주소를 알리고 **조회할 때마다** 승인을 받는다. 승인받은 뒤에만 `new`에 `--no-sandbox`를 붙인다. 예전 승인을 다시 쓰지 않는다.
- 누구나 글을 올리는 사이트나 처음 보는 사이트는 권하지 않는다. Mac이나 WSL에서 조회하도록 안내한다.
- 점검(`--dry-run`), `list`, `run`에는 `--no-sandbox`가 필요 없다.
