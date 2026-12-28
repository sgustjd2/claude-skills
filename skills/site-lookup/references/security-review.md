# 보안 점검 기록

- 대상: [kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer) 0.20.0, 커밋 `dca472c9d3ac82ec568c71670dd68b83a2abfd19`, MIT
- 점검일: 2026-12-29

## 확인한 것

- PyPI wheel의 코드가 위 커밋의 `src/reverse_api`와 일치한다.
- 난독화, 숨은 유니코드, 동봉 실행 파일, 사용 정보 수집, 의심스러운 외부 전송을 찾지 못했다.
- 잠긴 파이썬 의존성 57개를 OSV에서 조회했고 알려진 취약점이 없었다.
- 브라우저 도구 `chrome-devtools-mcp`는 1.12.0으로 고정돼 있다. GHSA-3pvj-jv98-qhjq와 GHSA-8qf9-62x2-82pp는 1.1.0에서 고쳐졌다.

패턴 검사와 핵심 파일 확인이며, 전체 코드를 한 줄씩 읽거나 백신으로 검사하지는 않았다.

## 남는 위험과 대응

| 위험 | 대응 |
|---|---|
| 기본 설정은 AI가 승인 없이 명령을 실행 | Mac·Linux는 `lookup.py`가 `--sandbox`를 강제 |
| Windows에는 샌드박스가 없음 | 조회마다 승인받아 `--no-sandbox`를 붙여야 실행. 토큰·암호로 보이는 환경변수는 빼고 실행. 파일 접근은 막지 못함 |
| 기본 설정은 사용자의 Chrome 로그인을 사용 | `--headless`로 별도 Chrome 사용 |
| ego lite에는 사용자의 로그인이 들어 있을 수 있음 | 읽기만 하고, 만든 코드는 쿠키 없이 실행. ego lite 자체는 이 점검의 대상이 아님 |
| 브라우저 자체는 샌드박스 밖에서 동작 | 로그인 없는 프로필만 사용 |
| 만든 코드를 다시 실행할 때는 샌드박스가 없음 | 실행 전에 코드를 읽음 |
| 만든 코드의 패키지를 묻지 않고 설치 | 검토한 패키지는 설치 없이 실행, 그 밖은 `--allow-install` 없이는 중단 |
| 새 버전에 악성 코드가 들어올 수 있음 | `requirements.lock`에 버전과 해시 고정 |

## 버전을 올릴 때

1. 새 커밋과 이전 커밋의 차이를 읽고, wheel이 소스와 같은지 비교한다.
2. 소스 폴더에서 `uv export --frozen --no-dev --no-emit-project`로 의존성을 뽑고 취약점을 조회한다.
3. `requirements.lock`과 이 문서를 바꾸고, 승인받은 뒤 `install.py`를 다시 실행한다.
