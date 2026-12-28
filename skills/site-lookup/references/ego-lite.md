# ego lite로 코드 만들기

먼저 `ego-browser skill`을 실행해 사용법을 읽는다. ego lite에는 사용자의 로그인이 들어 있을 수 있으므로 **읽기만 한다.** 글쓰기, 구매, 설정 변경, 메시지 전송은 하지 않는다.

1. **요청을 잡는다.** 화면을 열기 전에 `Network.enable`을 켠다. 데이터가 스크롤이나 다음 쪽에서 나오면 그 동작을 한 뒤 `page.events()`를 다시 읽는다. 이 함수는 읽은 기록을 비운다.
   ```js
   const task = await createTaskSpace("<작업 이름>");
   const page = task.page("p1");
   await page.cdp("Network.enable");
   await page.goto("<시작 주소>");
   await page.waitForSelector("<데이터가 보이는 요소>");
   const seen = (await page.events()).filter((e) =>
     e.method === "Network.responseReceived" && ["XHR", "Fetch", "Document"].includes(e.params.type));
   for (const e of seen) {
     const u = new URL(e.params.response.url);
     console.log(e.params.type, e.params.response.status, e.params.response.mimeType, u.origin + u.pathname, [...u.searchParams.keys()]);
   }
   ```
   `requestId`는 다음 실행에서 쓸 수 없을 수 있다. 응답은 같은 실행에서 `page.cdp("Network.getResponseBody", { requestId })`로 앞부분만 본다. 쿠키, 인증 헤더, 토큰 값은 출력하지 않는다.
2. **고른다.** JSON 요청이 있으면 그것을, 없으면 HTML 문서를 쓴다. 화면에 보이는 값과 응답이 같은지 비교한다.
3. **코드를 쓴다.** 임시 폴더에 `api_client.py`를 만든다.
   - 표준 라이브러리와 `requests`만 쓴다.
   - 결과는 JSON으로 stdout에, 건수와 오류는 stderr에 쓰고 실패하면 0이 아닌 코드로 끝낸다.
   - 쪽마다 1초 쉬고 최대 쪽수를 둔다. 사이트가 알려 준 전체 수가 있으면 읽은 수와 비교한다.
   - 쿠키 없이 요청한다. 쿠키가 있어야만 되면 로그인 데이터이므로 멈추고 알린다.
4. **보관한다.** 출력된 `run_id`로 SKILL.md 4번을 이어 간다.
   ```bash
   python3 scripts/lookup.py save "<원하는 데이터>" "<시작 주소>" <임시 폴더>/api_client.py
   ```
5. 끝나면 `task.finish({ keep: [] })`로 탭을 닫는다.

ego lite가 없으면 공식 안내(https://lite.ego.app/)를 알려 주고, 설치는 사용자 승인을 받는다. Linux용 설치 프로그램은 없다.
