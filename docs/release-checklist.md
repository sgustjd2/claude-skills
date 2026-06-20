# Release Checklist

변경 사항을 정리해 커밋하기 전 점검 목록입니다.

- [ ] 모든 스킬 검증: `python scripts/validate_skill_structure.py skills`
- [ ] 대상 스킬 패키징: `python scripts/package_skill.py skills/<name>`
- [ ] zip 내용 확인 (구조와 제외 파일이 올바른지)
- [ ] README 업데이트 (새 카테고리나 명령어가 있으면)
- [ ] 관련 docs 업데이트
- [ ] `git status`로 변경 파일 확인
- [ ] `dist/`와 zip 파일이 스테이징되지 않았는지 확인
- [ ] 변경 사항 커밋
- [ ] 푸시는 명시적으로 결정한 경우에만
