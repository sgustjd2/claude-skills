# Skills

재사용 가능한 스킬 패키지를 보관합니다.

각 스킬은 `skills/<name>/` 아래에 자체 완결적으로 둡니다.

- `SKILL.md` (필수): 프론트매터에 `name`과 `description`만 포함
- `references/` (선택): 긴 참고 자료
- `assets/` (선택): 템플릿과 정적 파일
- `agents/` (선택): 플랫폼별 인터페이스 메타데이터

작성 규칙은 `docs/skill-authoring-guide.md`를 참고하세요.

## 포함된 스킬

- `harness-architect` — 기존 저장소를 위한 프로젝트 맞춤형 AI 코딩 에이전트 하네스를 설계·검토·개선
- `pdf-report` — 본문 HTML만 써서 A4 PDF 보고서와 쪽 그림을 만들기
- `site-lookup` — 공식 API가 없는 사이트의 공개 데이터를 조회하고 다시 쓸 코드로 남기기
