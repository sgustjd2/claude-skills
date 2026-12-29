// 브라우저 페이지에서 실행하는 측정식. 결과의 problems는 0건이어야 하고, signature는 화면끼리 비교한다.
(async () => {
  await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 5000))]);
  const problems = [];
  const label = (el) => {
    const cls = typeof el.className === "string" && el.className ? "." + el.className.trim().split(/\s+/).join(".") : "";
    return `${el.tagName.toLowerCase()}${cls} "${(el.innerText || el.value || el.getAttribute("aria-label") || "").trim().slice(0, 24)}"`;
  };
  const add = (type, el, detail = "") => problems.push(`${type}: ${el ? label(el) : ""} ${detail}`.trim());
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1 && el.checkVisibility({ checkVisibilityCSS: true, checkOpacity: true });
  };
  const count = (list) => Object.fromEntries(Object.entries(list.reduce((a, v) => ((a[v] = (a[v] || 0) + 1), a), {})).sort((a, b) => b[1] - a[1]));
  const all = [...document.body.querySelectorAll("*")].filter((el) => !el.closest("svg") && visible(el));
  const vw = document.documentElement.clientWidth;

  if (document.documentElement.scrollWidth > vw + 1) {
    add("가로 넘침", null, `${document.documentElement.scrollWidth}px > ${vw}px`);
    const scrolls = (el) => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflowX !== "visible") return true; };
    all.filter((el) => el.getBoundingClientRect().right > vw + 1 && !scrolls(el)).slice(0, 3).forEach((el) => add("넘친 요소", el));
  }

  const lines = (el) => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const tops = [...range.getClientRects()].filter((r) => r.width > 1 && r.height > 8).map((r) => r.top + r.height / 2);
    return tops.sort((a, b) => a - b).filter((t, i) => i === 0 || t - tops[i - 1] > 10).length;
  };
  const buttons = all.filter((el) => el.matches('button, [role="button"], input[type="submit"], a[class*="btn"], a[class*="button"]'));
  const inputs = all.filter((el) => el.matches('input:not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="hidden"]):not([type="submit"]), select'));
  for (const el of buttons) {
    if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 2) add("버튼 글자 잘림", el);
    if (!el.querySelector("p, div, h2, h3") && lines(el) > 1) add("버튼 글자 줄바꿈", el);
    if (!(el.innerText || el.value || "").trim() && !el.getAttribute("aria-label") && !el.getAttribute("aria-labelledby") && !el.title) add("이름 없는 아이콘 버튼", el);
    if (el.getBoundingClientRect().height < 32) add("낮은 버튼", el, `${Math.round(el.getBoundingClientRect().height)}px`);
  }

  const texts = all.filter((el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));
  const emoji = /[\u{1F1E6}-\u{1F1FF}\u{1F300}-\u{1FAFF}\u2600-\u27BF\u2B00-\u2BFF]/u;
  const families = new Set();
  const rgb = (c) => (c.match(/[\d.]+/g) || []).map(Number);
  const lum = (c) => c.slice(0, 3).map((v) => ((v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const backdrop = (el) => {
    for (let p = el; p; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (s.backgroundImage !== "none") return null;
      const c = rgb(s.backgroundColor);
      if (c.length === 3 || c[3] === 1) return c;
      if (c[3] > 0) return null;
      if (["absolute", "fixed"].includes(s.position)) return null;
    }
    return [255, 255, 255];
  };
  for (const el of texts) {
    const s = getComputedStyle(el);
    const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join("");
    families.add(s.fontFamily.split(",")[0].replace(/["']/g, "").trim());
    if (emoji.test(own)) add("이모지·기호 글자", el);
    if (parseFloat(s.fontSize) < 12) add("12px 미만 글자", el, s.fontSize);
    if (el.scrollWidth > el.clientWidth + 1 && s.overflowX === "hidden" && s.textOverflow !== "ellipsis") add("잘린 글자", el);
    const bg = backdrop(el);
    if (bg && s.color.startsWith("rgb") && !el.closest(':disabled, [aria-disabled="true"], label:has(> input:disabled)')) {
      const [a, b] = [lum(rgb(s.color)), lum(bg)].sort((x, y) => y - x);
      const ratio = (a + 0.05) / (b + 0.05);
      const large = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.66 && +s.fontWeight >= 700);
      if (ratio < (large ? 3 : 4.5)) add("낮은 대비", el, ratio.toFixed(2));
    }
  }
  const generic = /^(system-ui|-apple-system|BlinkMacSystemFont|sans-serif|serif|monospace|ui-[a-z-]+|Arial|Helvetica|Apple SD Gothic Neo|Malgun Gothic)$/i;
  for (const f of families) {
    if (!generic.test(f) && ![...document.fonts].some((x) => x.family.replace(/["']/g, "") === f && x.status === "loaded")) add("불러오지 못한 폰트", null, f);
  }
  for (const img of all.filter((el) => el.tagName === "IMG" && el.complete && !el.naturalWidth)) add("깨진 이미지", img, img.src.slice(0, 60));

  const sizes = count(texts.map((el) => getComputedStyle(el).fontSize));
  const weights = count(texts.map((el) => getComputedStyle(el).fontWeight));
  const heights = (list) => count(list.map((el) => Math.round(el.getBoundingClientRect().height)));
  const radii = (list) => count(list.map((el) => getComputedStyle(el).borderTopLeftRadius));
  const primary = buttons.filter((el) => el.matches('.btn-primary, [class*="primary"]'));
  if (Object.keys(sizes).length > 8) add("글자 크기 종류 과다", null, Object.keys(sizes).join(", "));
  if (Object.keys(weights).length > 3) add("글자 두께 종류 과다", null, Object.keys(weights).join(", "));
  if (Object.keys(heights([...buttons.filter((b) => !b.matches('[role="tab"]')), ...inputs])).length > 4) add("컨트롤 높이 종류 과다", null, Object.keys(heights([...buttons, ...inputs])).join(", "));

  return {
    width: vw,
    problems: [...new Set(problems)],
    signature: {
      fonts: [...families], sizes, weights,
      h1: count([...document.querySelectorAll("h1")].map((el) => getComputedStyle(el).fontSize)),
      buttonHeights: heights(buttons), buttonRadii: radii(buttons),
      inputHeights: heights(inputs), inputRadii: radii(inputs),
      primaryColors: count(primary.map((el) => getComputedStyle(el).backgroundColor)), primaryCount: primary.length,
    },
  };
})()
