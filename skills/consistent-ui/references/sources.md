# 출처와 근거

규칙은 아래 자료를 보고 이 스킬의 말로 다시 썼다. 원문 자막과 캡션은 저장소에 두지 않는다. 자막은 자동 생성이라 숫자가 틀릴 수 있다.

## 분석한 범위 (2026-12-29)

| 자료 | 전체 | 확인한 방법 |
| --- | --- | --- |
| [마디아 YouTube](https://www.youtube.com/@UXUIDesign) 영상 | 908 | 896개는 자막으로 주제별 언급을 집계, 그중 50개는 자막을 끝까지 읽음, 화면까지 본 것은 2개 |
| 마디아 YouTube 쇼츠 | 508 | 제목 목록만 |
| [madia_designer Instagram](https://www.instagram.com/madia_designer/) | 293 | 캡션 전체. 릴스 영상 속 화면은 보지 않음 |
| [figma_tutor YouTube](https://www.youtube.com/@figma_tutor) | 367 | 309개 자막을 받아 내용이 충분한 237개로 주제별 언급을 집계, 그중 20개는 자막을 끝까지 읽음. 나머지 중 33개는 설명글과 약 5초 간격의 장면으로 확인 |
| [디자인 허브](https://designrefs.com/) | 사이트 500, 트렌드 33 | 저장소에 옮기지 않고 `scripts/find_refs.py`가 쓸 때마다 읽는다. 종류별로 고른 후보는 이 스킬이 정했다 |

figma_tutor에서 자막이 없는 25개는 보지 못했다. 장면으로 확인한 33개는 대부분 배경음악만 있는 짧은 영상이라 자막 대신 화면을 봤고, 장면 사이에 지나간 내용은 놓쳤을 수 있다.

마디아 영상에서 한 영상에 세 번 이상 언급된 주제는 여백, 아이콘, 모서리, 버튼, 그림자, 정렬, 글자 크기, 그라디언트, 위계 순으로 많았다. figma_tutor는 버튼, 토큰, 컴포넌트, 아이콘, AI 활용 순이다.

## 규칙별 출처

**통일**

- 규칙을 정하지 않으면 폰트와 모서리가 화면마다 달라진다 ([영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=429s))
- 토큰 → 작은 컴포넌트 → 큰 컴포넌트 → 페이지 순서로 만든다 ([영상](https://www.youtube.com/watch?v=cSx1GCgoCrU&t=426s), [영상](https://www.youtube.com/watch?v=wY45jUvZ9nI&t=2105s))
- 판단 기준은 파일 하나에만 둔다 ([영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=972s))
- 화면에는 역할 이름이 붙은 토큰만 쓴다 ([영상](https://www.youtube.com/watch?v=VOhYjyNjshk&t=733s), [영상](https://www.youtube.com/watch?v=nOwot3XTTMU&t=60s))
- 빠진 컴포넌트는 화면에서 임시로 만들지 않고 원본에 추가한다 ([영상](https://www.youtube.com/watch?v=wY45jUvZ9nI&t=5452s))
- 화면 구성 없이 디자인 시스템만 주면 컴포넌트를 억지로 다 쓴다 ([영상](https://www.youtube.com/watch?v=wY45jUvZ9nI&t=5150s))
- 기존 디자인 시스템도 대비, 버튼 높이, 여백 배수, 빠진 상태를 점검하고 원본에서 고친다 ([영상](https://www.youtube.com/watch?v=UgleRwChTv8&t=21s)). 영상은 버튼을 44·40·32로 고쳤지만 이 스킬은 52·44·36을 유지한다
- 선언만으로는 지켜지지 않아 스크립트로 검사한다 ([영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=1094s), [영상](https://www.youtube.com/watch?v=Qe2A_56bXhs&t=301s))

**AI 티**

- 카드·버튼·메뉴의 그림자, 발광, 그라디언트와 색색 아이콘을 뺀다 ([영상](https://www.youtube.com/watch?v=IFVKj-gBoFM&t=121s), [영상](https://www.youtube.com/watch?v=IFVKj-gBoFM&t=1089s))
- 강조색은 가장 중요한 한 곳에 쓴다 ([영상](https://www.youtube.com/watch?v=w9vBVPCH69Q&t=182s), [영상](https://www.youtube.com/watch?v=ng_XUF1UaDE&t=426s))
- 크기·두께·색·여백의 차이가 없으면 AI가 만든 것처럼 보인다 ([영상](https://www.youtube.com/watch?v=tml7NkiT5S4&t=1279s))
- 이유 없는 겹침과 복잡한 다단 구조를 뺀다 ([영상](https://www.youtube.com/watch?v=MQncAV0z2Dk&t=0s))

**깨짐**

- AI가 직접 그린 SVG 아이콘은 모양이 깨지므로 라이브러리를 쓴다 ([영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=5774s))
- 고정 크기 대신 내용에 맞는 크기를 쓴다 ([영상](https://www.youtube.com/watch?v=blgDuEJjAwQ&t=1411s), [영상](https://www.youtube.com/watch?v=4ZxycwHqSDE&t=2131s))
- 320 폭에서도 깨지지 않아야 한다 ([영상](https://www.youtube.com/watch?v=MwwIcV7QJhU&t=0s))
- 화면을 브라우저로 보고 고친다. 긴 글, 0건, 오류 상태도 확인한다 ([영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=4187s), [영상](https://www.youtube.com/watch?v=yQcR1Dz5UDA&t=4864s))

**글자·컨트롤**

- 나란한 글자 크기는 확실히 차이 나게 한다 ([영상](https://www.youtube.com/watch?v=tml7NkiT5S4&t=670s))
- 12는 날짜·부가 정보용 최소 크기다 ([영상](https://www.youtube.com/watch?v=PN2UEPWlry4&t=122s))
- 버튼·셀렉트·입력창은 높이를 공유한다 ([영상](https://www.youtube.com/watch?v=aVDs6w1C1ko&t=967s))
- 나란한 버튼 둘은 채움과 외곽선으로 세기를 나눈다 ([영상](https://www.youtube.com/watch?v=tdzXokWhJgs&t=1093s))
- 본문 대비 4.5:1, 누르는 영역 44px, 항상 보이는 라벨 ([영상](https://www.youtube.com/watch?v=4ZxycwHqSDE&t=363s), [영상](https://www.youtube.com/watch?v=4ZxycwHqSDE&t=545s))

- 드롭다운은 목록 폭을 입력창과 맞추고 가리킨 항목을 표시한다 ([영상](https://www.youtube.com/watch?v=g4UsLMQTx_Q&t=2s))
- 견본 내용은 한글 이름·날짜·주소로 채우고 맞춤법을 검사한다 ([영상](https://www.youtube.com/watch?v=LEKJCDJhgJw&t=4s))

**화면 종류**

- 상세 화면의 탭은 고정된 헤더 높이만큼 내려서 붙인다 ([영상](https://www.youtube.com/watch?v=LSPepXQUnd0&t=15s))
- 상품 화면은 배너를 줄여 상품이 빨리 보이게 한다 ([영상](https://www.youtube.com/watch?v=CYhJxtcL5B0&t=62s))

## 이 스킬이 직접 정한 것

위 자료에 근거가 없거나 의견이 갈려서 정한 값이다. 프로젝트에 맞지 않으면 바꿔도 된다.

- 고정 영역의 배경색, `scroll-margin-top`, 본문 끝 여백, 드롭다운의 키보드 조작
- 이모지를 아이콘으로 쓰지 않기, Lucide 한 세트로 고정하기. 마디아는 이모지를 포인트로 쓰는 예도 보여 준다.
- 토큰의 구체적인 값: 글자 단계, 모서리 6·8·12, 컨트롤 높이 36·44·52, 색
- 폰트가 실제로 불러와졌는지 측정하기, 화면끼리 측정값 비교하기, 이미지가 없을 때의 처리
- 카드 속 카드와 왼쪽 색 띠 카드 금지를 검사 항목으로 만든 것

## 갱신 기록

| 날짜 | 버전 | 새로 본 자료 | 바뀐 규칙 |
| --- | --- | --- | --- |
| 2026-12-29 | 0.1.0 | 위 범위 전체 | 첫 버전 |
| 2026-12-29 | 0.1.2 | figma_tutor 33개 (ego lite로 설명글과 장면 확인) | 기존 디자인 시스템 점검, 스크롤 고정, 직접 만든 드롭다운, 한글 견본 내용 |
