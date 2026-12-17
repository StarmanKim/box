# 방학 플래너 발표 자료 다시 만들기

1. `python3 gen_svg.py` → `svg/`에 배경·전경 SVG 40개 생성
2. `node render.js` → `png/`로 렌더링(전경은 투명 배경)
3. `python3 make_webp.py` → `webp/`로 변환
4. `fonts/`에 `noto-kr.woff2`(Noto Sans KR, KS X 1001 한글 2,350자 부분 글꼴)와 `sg.woff2`(Space Grotesk)를 둔다
   (google/fonts 저장소의 가변 글꼴을 `pyftsubset`으로 줄인 것)
5. `python3 build.py ../index.html` → 글꼴·그림을 모두 넣은 단일 HTML 생성

본문 글자는 `content.py`, 화면 구성·스크립트는 `template.html`에서 고칩니다.
