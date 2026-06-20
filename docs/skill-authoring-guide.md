# Skill Authoring Guide

스킬을 작성하는 방법을 정리한 문서입니다.

## 스킬 폴더 구조

```text
skills/<name>/
├── SKILL.md
├── agents/            # 선택: 플랫폼별 인터페이스 메타데이터
├── references/        # 선택: 긴 참고 자료
└── assets/            # 선택: 템플릿, 정적 파일
    └── templates/
```

## SKILL.md 프론트매터

```md
---
name: my-skill
description: 이 스킬이 무엇을 하고 언제 쓰는지 한 문장으로 설명.
---
```

- 프론트매터에는 `name`과 `description`만 둡니다.
- `name`은 소문자와 하이픈만 사용하고 폴더명과 일치해야 합니다.
- `description`은 비어 있으면 안 됩니다.

## references

- 길거나 자주 바뀌지 않는 지식은 `references/`로 옮깁니다.
- `SKILL.md`는 짧고 실행 중심으로 유지합니다.

## assets

- 그 스킬에만 속하는 재사용 템플릿은 `assets/templates/`에 둡니다.
- 큰 바이너리 파일은 번들하지 않습니다.

## scripts

- 검증과 패키징은 `scripts/`의 공통 스크립트를 사용합니다.

## 언제 내용을 분리하나

- `SKILL.md`가 길어지면(대략 500줄 초과) 참고 자료를 `references/`로 분리합니다.
- 출력 구조가 반복되면 템플릿으로 추출합니다.
