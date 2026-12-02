# 림팩스컨설팅 SEO·GEO 사이트 패키지

`https://rimpax.com/` 의 기존 콘텐츠를 그대로 살리면서, 검색엔진(SEO)과 AI 검색·인용(GEO)에 맞게 새로 만든 정적 사이트 패키지입니다. 외부 CSS·폰트·스크립트 의존성이 전혀 없습니다(모든 스타일 인라인, 이미지는 로컬 생성).

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 메인 페이지. 인라인 CSS + Organization / ProfessionalService / WebSite / FAQPage JSON-LD 4종 |
| `404.html` | GitHub Pages·정적 호스팅용 404 페이지 |
| `robots.txt` | 검색엔진 + AI 크롤러 허용, `sitemap.xml` 지정 |
| `sitemap.xml` | 단일 URL 사이트맵, `lastmod 2026-12-02` |
| `llms.txt` | AI 엔진용 구조화 요약(서비스·FAQ·연락처) |
| `CNAME.pending` | `rimpax.com` — DNS 전환 전까지는 `CNAME.pending` 으로 보관(그대로 커밋되면 GitHub Pages가 커스텀 도메인을 붙여 `github.io` 프리뷰가 기존 사이트로 넘어감). DNS 전환 시 `README`의 3단계에서 `CNAME` 으로 되돌립니다. |
| `favicon.svg`, `assets/favicon-32.png`, `assets/apple-touch-icon.png` | 파비콘 |
| `assets/logo.png` (512×512) | Organization 스키마 로고 |
| `assets/og-image.png` (1200×630) | Open Graph / Twitter 카드 이미지 |
| `.nojekyll` | GitHub Pages가 파일을 그대로 서빙하도록 |
| `_build/make_assets.py` | 로고·OG 이미지·파비콘 생성 스크립트(PIL) |
| `_build/validate.py` | JSON-LD·XML·HTML 구조·링크·색인 태그 검증 스크립트 |

## 배포 방법 (GitHub Pages 기준)

1. GitHub에 새 저장소를 만들고 **이 폴더의 내용물**(index.html 등)을 저장소 루트에 올립니다.
   - `_build/` 는 올리지 않아도 됩니다.
2. 저장소 **Settings → Pages → Source: Deploy from a branch → main / (root)** 를 선택합니다.
3. **Custom domain** 에 `rimpax.com` 을 입력합니다(`CNAME` 파일이 이미 있으면 자동 인식).
4. 도메인 DNS 설정
   - Apex(`rimpax.com`) A 레코드: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `www` CNAME: `<GitHub사용자명>.github.io`
5. 인증서가 발급되면 **Enforce HTTPS** 를 켭니다.
6. 배포 후 Google Search Console·네이버 서치어드바이저·Bing Webmaster Tools에 `https://rimpax.com/sitemap.xml` 을 제출합니다.

> 기존 `rimpax.com` 은 다른 호스팅(현재 ChatGPT Sites 계열)에서 서비스 중입니다. DNS를 바꾸면 기존 사이트가 내려가므로, **게시 시점과 방식은 대표님 확인 후 진행**해야 합니다. GitHub가 아닌 호스팅(Netlify, Cloudflare Pages, cafe24 등)을 쓸 경우 `CNAME` 파일은 무시해도 됩니다.

## 게시 전 대표님 확인이 필요한 항목

- **주소**: `서울특별시 금천구 디지털로10길 37 가산아스크타워 17층` — 기존 사이트에는 표기되어 있지 않아, 작업 지시에 있던 주소를 그대로 넣었습니다. 실제 사무실 표기와 우편번호를 확인해 주세요.
- **이메일**: `rimpax777@gmail.com` — 공개용으로 쓸 주소인지 확인해 주세요.
- **전화번호**: `010-9717-2062` — 대표님이 공개 연락처로 확정해 주셔서 연락처 카드·푸터·JSON-LD(`+82-10-9717-2062`)·`llms.txt`에 반영했습니다.
- **사업자등록번호**: 확인되지 않아 넣지 않았습니다. 푸터에 추가하면 E-E-A-T에 도움이 됩니다.
- **대표 약력·자격**: 확인된 내용이 없어 최소한(대표 홍승수)만 표기했습니다. 경력·자격·소속이 있으면 보강을 권합니다.
- **기존 사이트 푸터의 두 번째 상담 폼**: `1FAIpQLSfz8LCj...` 폼이 별도로 있습니다. 이번 패키지에는 지시대로 `1FAIpQLScqBEUL...` 폼만 사용했습니다.

## SEO·GEO 적용 내용

- `lang="ko-KR"`, UTF-8, viewport, 단일 `<h1>`, H2→H3 위계, 건너뛰기 링크, 스킵 가능한 내비게이션
- 타이틀: `림팩스컨설팅 | 중소기업 정책자금 · 정부지원사업 · 경영컨설팅`
- 메타 description, `robots: index, follow, max-image-preview:large`, canonical, hreflang(ko-KR/x-default)
- Open Graph 전체 세트 + Twitter `summary_large_image` + 1200×630 OG 이미지
- JSON-LD: `Organization`(대표·주소·전화·이메일·sameAs), `ProfessionalService`(4개 서비스 OfferCatalog), `WebSite`, `FAQPage`(가시 FAQ 8문항과 1:1 대응)
- AI 인용을 고려한 자기완결형 FAQ 답변, 질문형 H3, 서비스별 주요내용·강점·기대효과 구조화
- `robots.txt`에 Googlebot·Bingbot·Yeti·Daumoa와 OAI-SearchBot·ChatGPT-User·GPTBot·ClaudeBot·Claude-SearchBot·Claude-User·PerplexityBot·Perplexity-User·Google-Extended·Applebot·CCBot 허용
- `llms.txt`(Google Search에는 영향 없음, 비(非)Google AI 엔진용 참고 파일)
- JavaScript 0줄(모바일 메뉴는 `<details>`), 이미지 로컬, 외부 요청은 의도된 링크뿐

## 검증

```bash
cd work/rimpax-seo-site
python3 _build/validate.py     # JSON-LD / XML / HTML 구조 검사
python3 -m http.server 8000    # 로컬 미리보기 (http://localhost:8000)
```

## 변경 이력 (git)

| 커밋 | 내용 |
|---|---|
| `v1: initial SEO+GEO site with phone number` | 최초 SEO·GEO 패키지 (전화번호 반영 상태) |
| `v2: apply CRO copywriting improvements 1, 2, 4` | 히어로 H1 성과 중심 문구, CTA `우리 기업 맞춤 진단 신청` + 안심 문구, FAQ #8 전화번호 추가 및 JSON-LD 1:1 동기화 |

### v2 CRO·카피 개선 요지

1. **히어로 H1**: `막힌 정책자금·정부지원사업, 진단부터 선정까지 한 번에 설계합니다` — 영문 브랜드 라인(`REAL IMPACT XOLUTIONS CONSULTING GROUP`)은 H1 위 작은 아이브로 라벨로 내리고, H1은 고객이 겪는 문제+결과 중심으로 교체. `림팩스컨설팅`은 헤더·히어로 라벨·타이틀/OG 메타데이터에 유지.
2. **CTA**: 히어로·문의 섹션 주 버튼을 `CONTACT US` → `우리 기업 맞춤 진단 신청`(Google Form 링크 동일). 버튼 바로 아래 `1분 설문 접수 · 영업일 1일 내 회신 · 상담 내용 비밀유지`와 전화·이메일을 함께 노출해 신청 부담을 낮춤.
4. **FAQ #8**: `상담은 어떻게 신청하나요?` 답변에 `010-9717-2062`(tel: 링크)를 추가하고, 가시 FAQ 문단과 `FAQPage` JSON-LD `acceptedAnswer.text`를 1:1 동일 문구로 동기화. `llms.txt` FAQ·상담 섹션도 동일 내용으로 갱신.
