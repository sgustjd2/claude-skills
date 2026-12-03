---
name: pdf-report
description: 시험·검토·조사 결과를 A4 PDF 보고서로 만들거나 다시 다듬을 때 쓴다. "PDF 보고서", "보고서 만들어줘", "시험 결과 정리해서 PDF로" 요청이 해당한다. PDF 합치기·나누기·글자 추출·서식 채우기는 해당 없다.
---

# PDF 보고서

본문만 HTML로 쓰고, 모양과 PDF 변환은 `scripts/build.py`가 맡는다. 아래 경로는 이 파일이 있는 폴더 기준이다.

## 순서

1. **기록을 모은다.** 횟수·시간·날짜·환경은 로그와 결과 파일에서 가져온다. 합계나 중앙값은 암산하지 않고 계산해서 옮긴다. 기록에 없는 값은 채우지 않는다.
2. **성공 기준을 확인한다.** 정해 둔 기준이 없으면 사용자에게 묻는다. 결과를 보고 기준을 맞추지 않는다.
3. `assets/templates/body.html`을 보고서 폴더에 `body.html`로 복사해 채운다.
4. 보고서 폴더에서 만든다. `-B`는 스킬 폴더에 캐시를 남기지 않는다.
   ```bash
   python -B <skill-folder>/scripts/build.py body.html -o report.html --png preview
   ```
5. `preview`의 쪽 그림을 모두 열어 본다. 표가 쪽에 걸리거나 제목만 남은 쪽이 없는지 확인한다.
6. 파일 경로, 기록과 맞춰 본 것, 채우지 못한 것을 알려 준다.

## 쓰는 법

- 앞 1~2쪽만 읽어도 결과를 알게 한다. 결론 바로 뒤에 결과 표와 되는 것·안 되는 것 표를 두고, 구성 설명과 조건은 그 뒤에 둔다.
- 결론의 굵은 줄은 제목 낱말이 아니라 판단 문장으로 쓴다.
- 수치에는 횟수와 조건을 붙인다. 1회만 잰 값은 1회라고 쓴다.
- 직접 확인한 것, 문서에서 읽은 것, 하지 않은 것을 섞지 않는다. 하지 않은 것은 "남은 것"에 적는다.
- 파일·명령·식별자는 `<code>`, 링크는 `<a href>`를 쓴다. PDF에서도 눌린다.

## 부품

| 쓰는 곳 | HTML |
|---|---|
| 제목 아래 한 줄 | `<p class="sub">` |
| 결론 번호 목록 | `<div class="panel"><ol class="numbered"><li><b>판단</b>근거<small>출처</small></li></ol></div>` |
| 표 | `<div class="panel"><table>` |
| 순서 설명(누가 하는지 표시) | `<ol class="flow">` + `<span class="pill">`, `pill blue`, `pill green` |
| 덧붙임 / 남은 것·주의 | `<blockquote>` / `<blockquote class="limit">` |
| 구성 요소 2열 | `<div class="grid"><div class="cell"><h4>…</h4><p>…</p></div></div>` |
| 사진 나란히 | `<div class="panel"><div class="shots"><img …></div><p class="caption">…</p></div>` |
| 파일 내용 상자 | `<div class="source"><div><code>이름</code>설명</div><pre>…</pre></div>` |

## 쪽 나눔

| 상황 | 방법 |
|---|---|
| 짧은 표나 상자가 두 쪽에 갈림 | `keep` 클래스를 더함 |
| 부록 제목만 쪽 아래에 남음 | 그 제목에 `class="newpage"` |
| 별첨이 한두 줄만 다음 쪽으로 넘어감 | 앞의 설명이나 빈 줄을 줄인다 |

## 안전 장치와 한계

- 사설 IP, 사용자 홈 경로, 개인 키, 일부 토큰 모양이 있으면 만들지 않는다. 값을 지우거나 부르는 이름으로 바꾼다.
- 이름·계좌번호 같은 개인 정보와 그림 속 글자는 잡지 못한다. 직접 확인한다.
- 만든 HTML에서는 스크립트가 막히고, 바깥에서 받는 것은 글꼴(Google Fonts의 IBM Plex)뿐이다. 못 받으면 PC의 글꼴로 나온다. 그림은 `body.html`이 있는 폴더 안의 파일만 넣는다.
- 필요한 것: Python 3.10 이상, PDF에는 Edge·Chrome·Chromium, 쪽 그림에는 `pypdfium2`와 `Pillow`.
- 보고서를 밖으로 보내거나 게시할지는 사용자가 정한다.
