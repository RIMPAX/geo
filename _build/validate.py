#!/usr/bin/env python3
"""SEO/GEO 패키지 검증: JSON-LD, sitemap XML, HTML 구조·내부 링크."""
import html as htmllib
import json
import os
import re
import sys
from html.parser import HTMLParser
from lxml import etree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok, fail = [], []


def check(cond, label, detail=""):
    (ok if cond else fail).append((label, detail))


html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# ---------------------------------------------------------------- 1. JSON-LD
blocks = re.findall(
    r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
types = []
for i, b in enumerate(blocks, 1):
    try:
        data = json.loads(b)
        types.append(data.get("@type"))
        ok.append((f"JSON-LD #{i} json.loads", data.get("@type")))
    except json.JSONDecodeError as e:
        fail.append((f"JSON-LD #{i} json.loads", str(e)))
check(len(blocks) == 4, "JSON-LD 블록 4개", f"{len(blocks)}개")
for required in ("Organization", "ProfessionalService", "WebSite", "FAQPage"):
    check(required in types, f"JSON-LD 타입 {required}", str(types))

# ---------------------------------------------------------------- 2. sitemap
try:
    tree = etree.parse(os.path.join(ROOT, "sitemap.xml"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [e.text for e in tree.xpath("//sm:url/sm:loc", namespaces=ns)]
    lastmods = [e.text for e in tree.xpath("//sm:url/sm:lastmod", namespaces=ns)]
    ok.append(("sitemap.xml lxml 파싱", "urlset namespace 정상"))
    check(locs == ["https://rimpax.com/"], "sitemap URL", str(locs))
    check(lastmods == ["2026-12-02"], "sitemap lastmod", str(lastmods))
except Exception as e:  # noqa: BLE001
    fail.append(("sitemap.xml lxml 파싱", str(e)))

# ---------------------------------------------------------------- 3. head/meta
def has(pattern):
    return re.search(pattern, html, re.I | re.S) is not None

check(has(r'<html lang="ko-KR">'), "html lang=ko-KR")
check(has(r'<meta charset="utf-8">'), "charset utf-8")
check(has(r'name="viewport"'), "viewport")
check(has(r'<title>림팩스컨설팅 \| 중소기업 정책자금 · 정부지원사업 · 경영컨설팅</title>'), "title")
check(has(r'<meta name="description" content="[^"]{50,}"'), "meta description")
check(has(r'<meta name="robots" content="index, follow'), "meta robots")
check(has(r'<link rel="canonical" href="https://rimpax.com/">'), "canonical")
for p in ("og:type", "og:title", "og:description", "og:url", "og:locale",
          "og:site_name", "og:image"):
    check(has(rf'property="{p}"'), f"meta {p}")
check(has(r'name="twitter:card" content="summary_large_image"'), "twitter card")
check(has(r'name="twitter:title"'), "twitter title")
check(has(r'name="twitter:image"'), "twitter image")

# description length
m = re.search(r'<meta name="description" content="([^"]+)"', html)
desc = m.group(1) if m else ""
check(30 <= len(desc) <= 160, "description 길이", f"{len(desc)}자")

# ---------------------------------------------------------------- 4. structure
h1 = re.findall(r"<h1[ >].*?</h1>", html, re.S)
check(len(h1) == 1, "단일 h1", f"{len(h1)}개")
h2 = re.findall(r"<h2[ >]", html)
h3 = re.findall(r"<h3[ >]", html)
check(len(h2) >= 6, "h2 개수", str(len(h2)))
ok.append(("heading 개수", f"h1=1, h2={len(h2)}, h3={len(h3)}"))

# section aria-labelledby targets
ids = set(re.findall(r'\sid="([^"]+)"', html))
for target in re.findall(r'aria-labelledby="([^"]+)"', html):
    check(target in ids, f"aria-labelledby 대상 #{target}")

# internal anchors
for href in sorted(set(re.findall(r'href="#([^"]+)"', html))):
    check(href in ids, f"내부 앵커 #{href}")

# external links: all have rel noopener when target=_blank
blanks = re.findall(r'<a\b[^>]*target="_blank"[^>]*>', html)
check(len(blanks) > 0, "외부 링크 존재", f"{len(blanks)}개")
check(all("noopener" in b for b in blanks), "target=_blank rel=noopener")

# preserved real URLs
for u in ("https://rimpax-funding-1128.hongseungsoo.chatgpt.site/",
          "https://docs.google.com/forms/d/e/1FAIpQLScqBEUL1CP4bjmVxR5LQSGMSjW3bKOBC50CtjcQjAjDb2Qu5A/viewform?pli=1"):
    check(u in html, "기존 링크 유지", u[:60])

# no external deps (stylesheet/script src/font)
check(not re.search(r'<link[^>]+rel="stylesheet"[^>]+href="https?://', html), "외부 stylesheet 없음")
check(not re.search(r"<script[^>]+src=", html), "외부 script 없음")
check(not re.search(r"@import\s+url\(['\"]?http", html), "CSS @import 없음")
check("fonts.googleapis" not in html, "Google Fonts 미사용")

# local assets referenced must exist
for path in sorted(set(re.findall(r'(?:href|src|content)="(assets/[^"]+)"', html))):
    check(os.path.isfile(os.path.join(ROOT, path)), f"로컬 자산 {path}")

# FAQ schema text appears in visible page
faq = json.loads(blocks[3])
missing = [q["name"] for q in faq["mainEntity"]
           if q["name"] not in html.replace("<wbr>", "")]
check(not missing, "FAQ 스키마·본문 질문 일치", str(missing[:2]))

# 문항·답변 전문 대조 (가시 FAQ ↔ FAQPage)
faq_html = html.split('id="faq"', 1)[1].split("</section>", 1)[0]
items = re.findall(
    r'<div class="faq-item">\s*<h3>.*?<span>(.*?)</span></h3>\s*<p>(.*?)</p>\s*</div>',
    faq_html, re.S)
check(len(items) == len(faq["mainEntity"]), "가시 FAQ 문항 수",
      f"{len(items)} / 스키마 {len(faq['mainEntity'])}")


def plain(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", htmllib.unescape(s)).strip()


for i, ((q_text, a_text), entity) in enumerate(zip(items, faq["mainEntity"]), 1):
    check(plain(q_text) == entity["name"], f"FAQ Q{i} 문항 일치", q_text[:30])
    check(plain(a_text) == entity["acceptedAnswer"]["text"],
          f"FAQ Q{i} 답변 일치", plain(a_text)[:40])

# footer company info
for t in ("홍승수", "디지털로10길 37", "가산아스크타워 17층", "rimpax777@gmail.com"):
    check(t in html, "E-E-A-T 정보", t)

# ---------------------------------------------------------------- 4b. 연락처(전화)
PHONE_DISPLAY = "010-9717-2062"
PHONE_INTL = "+82-10-9717-2062"
tel_links = len(re.findall(rf'href="tel:{re.escape(PHONE_DISPLAY)}"', html))
check(tel_links >= 2, "전화 tel: 링크(연락처·푸터)", f"{tel_links}곳")
check(f">{PHONE_DISPLAY}</a>" in html, "전화번호 표기", PHONE_DISPLAY)
for typ in ("Organization", "ProfessionalService"):
    blk = next((json.loads(b) for b in blocks if json.loads(b).get("@type") == typ), {})
    check(blk.get("telephone") == PHONE_INTL, f"JSON-LD {typ} telephone",
          str(blk.get("telephone")))

# ---------------------------------------------------------------- 4c. CRO 문구
CTA = "우리 기업 맞춤 진단 신청"
REASSURE = "1분 설문 접수 · 영업일 1일 내 회신 · 상담 내용 비밀유지"
check(html.count(CTA) >= 3, "CTA 문구(히어로·문의·FAQ)", f"{html.count(CTA)}곳")
check("CONTACT US" not in html, "구 CTA 문구 제거")
check(html.count(REASSURE) >= 2, "CTA 안심 문구(히어로·문의)", f"{html.count(REASSURE)}곳")
check(h1 and "막힌 정책자금·정부지원사업" in h1[0] and "진단부터 선정까지" in h1[0],
      "h1 성과 중심 문구", plain(h1[0])[:40] if h1 else "h1 없음")
check("REAL IMPACT XOLUTIONS CONSULTING GROUP" in html, "브랜드 라벨 유지")

# ---------------------------------------------------------------- 5. html balance
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"</{tag}> 닫는 태그 초과 {self.getpos()}")
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            self.errors.append(f"</{tag}> 불일치 (열림 {self.stack[-1]}) {self.getpos()}")


b = Balance()
b.feed(html)
check(not b.errors, "HTML 태그 균형", "; ".join(b.errors[:3]))
check(not b.stack, "HTML 미닫힘 태그", str([t for t, _ in b.stack][:5]))

# ---------------------------------------------------------------- 6. robots
robots = open(os.path.join(ROOT, "robots.txt"), encoding="utf-8").read()
for bot in ("Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User",
            "ClaudeBot", "PerplexityBot"):
    check(bot in robots, f"robots.txt {bot} 허용")
check("Sitemap: https://rimpax.com/sitemap.xml" in robots, "robots.txt Sitemap")

# ---------------------------------------------------------------- 7. CNAME / llms
# 프리뷰 단계에서는 CNAME.pending, DNS 전환 후에는 CNAME 으로 존재한다.
cname_path = next((os.path.join(ROOT, n) for n in ("CNAME", "CNAME.pending")
                   if os.path.exists(os.path.join(ROOT, n))), None)
check(cname_path is not None, "CNAME 또는 CNAME.pending 존재")
if cname_path:
    check(open(cname_path, encoding="utf-8").read().strip() == "rimpax.com", "CNAME 값")
llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
check(llms.startswith("# 림팩스컨설팅"), "llms.txt 제목")
check("https://rimpax.com/" in llms and "rimpax777@gmail.com" in llms, "llms.txt 연락처")
check(PHONE_DISPLAY in llms, "llms.txt 전화번호", PHONE_DISPLAY)
check(CTA in llms, "llms.txt CTA 문구")
check(REASSURE in html and "영업일 1일 내 회신" in llms, "llms.txt 회신 안내")

# ---------------------------------------------------------------- report
print(f"PASS {len(ok)} / FAIL {len(fail)}\n")
for label, detail in ok:
    print(f"  ✓ {label}" + (f" — {detail}" if detail and label != detail else ""))
if fail:
    print("\n실패:")
    for label, detail in fail:
        print(f"  ✗ {label} — {detail}")
sys.exit(1 if fail else 0)
