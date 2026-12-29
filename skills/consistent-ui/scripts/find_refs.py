#!/usr/bin/env python3
"""프로젝트 종류에 맞는 레퍼런스 사이트와 트렌드를 designrefs.com에서 읽어 보여 준다.

  python3 find_refs.py                # 종류 목록
  python3 find_refs.py landing        # 랜딩에 맞는 사이트, 디자인 시스템, 트렌드
  python3 find_refs.py --check        # 아래 이름이 지금 목록에 모두 있는지 확인

목록은 매번 새로 읽는다. 저장소에 복사본을 두지 않는다.
"""

import re
import sys
import urllib.request

URL = "https://designrefs.com/llms-full.txt"

# 종류: (설명, 갤러리, 디자인 시스템·지침, 트렌드를 볼지)
KINDS = {
    "landing": ("소개·랜딩·서비스 홍보", ["Nook", "Supahero", "SaaS Landing Page", "One Page Love", "Land-book"], [], True),
    "company": ("회사·병원·매장 홈페이지", ["Nook", "지디웹 (GDWEB)", "디비컷 (DBCUT)", "Minimal Gallery", "Siteinspire"], [], True),
    "portfolio": ("포트폴리오·브랜드·행사", ["Recent (구 Godly)", "Awwwards", "One Page Love", "Httpster"], [], True),
    "content": ("블로그·뉴스·강의", ["Minimal Gallery", "Siteinspire", "Nook"], [], True),
    "shop": ("쇼핑·주문·예약", ["유아이볼 (UIBowl)", "What Was IT", "Nook", "Baymard Institute"], ["Shopify Polaris"], False),
    "app": ("모바일 앱", ["What Was IT", "유아이볼 (UIBowl)", "Mobbin", "Page Flows"], ["토스 디자인 시스템 (TDS)", "SEED Design (당근)", "Apple HIG", "Material Design 3"], False),
    "dashboard": ("관리 화면·SaaS·업무 도구", ["SaaSFrame", "Nicelydone", "Refero", "Mobbin"], ["Montage (원티드)", "Ant Design", "IBM Carbon", "Atlassian Design System"], False),
    "public": ("공공·교육·복지", ["지디웹 (GDWEB)", "디비컷 (DBCUT)"], ["KRDS 디지털정부서비스 UI/UX", "WCAG 2.2 Quick Reference"], False),
    "email": ("이메일·뉴스레터", ["Really Good Emails"], [], False),
}


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "consistent-ui-skill"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def parse(text):
    sites = {}
    for name, url, desc in re.findall(r"^- \[(.+?)\]\((https?://[^)\s]+)\): (.+)$", text, flags=re.M):
        sites.setdefault(name, (url, desc))
    head = re.search(r"^## (\d{4}) 디자인 트렌드$", text, flags=re.M)
    trends = []
    if head:
        body = text[head.end():].split("\n## ", 1)[0]
        trends = re.findall(r"^- \*\*(.+?)\*\* \((.+?)\): (.+)$", body, flags=re.M)
    return sites, head.group(1) if head else "", trends


def main(arg):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if arg not in KINDS and arg != "--check":
        for kind, (label, *_) in KINDS.items():
            print(f"{kind:10} {label}")
        return 0 if arg is None else 2
    try:
        sites, year, trends = parse(fetch())
    except OSError as exc:
        print(f"designrefs.com을 읽지 못했다: {exc}\n레퍼런스 없이 진행하고 그 사실을 보고한다.")
        return 1

    if arg == "--check":
        missing = sorted({n for _, g, s, _ in KINDS.values() for n in g + s} - set(sites))
        print(f"사이트 {len(sites)}개, {year} 트렌드 {len(trends)}개, 목록에서 사라진 이름: {', '.join(missing) or '없음'}")
        return 1 if missing or not trends else 0

    label, galleries, systems, use_trends = KINDS[arg]
    print(f"# {label}")
    for title, names in (("갤러리", galleries), ("디자인 시스템·지침", systems)):
        if names:
            print(f"\n## {title}")
        for name in names:
            if name in sites:
                print(f"- {name} {sites[name][0]}\n  {sites[name][1]}")
            else:
                print(f"- {name}: 지금 목록에 없음")
    if use_trends:
        print(f"\n## {year} 트렌드 중 화면에 쓸 수 있는 것 (최대 하나, 안 써도 된다)")
        for name, area, desc in trends:
            if re.search("UI|웹|컬러|타이포", area):
                print(f"- {name} ({area}): {desc}")
    print("\n출처: https://designrefs.com/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
