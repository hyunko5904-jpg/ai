# 한국 코스피·코스닥 전 종목 주요 섹터 분류표

KRX 상장법인 전체(코스피·코스닥)를 20개 주요 섹터(**2차전지**, **친환경·신재생** 별도 섹터 포함)로 분류하고, 매주 평일 장 마감 후(한국시간 16:00) GitHub Actions로 종목·시가총액·현재가·등락률을 자동 업데이트합니다.

## 파일 구성
- `fetch_data.py`: KRX KIND 상장법인목록 및 네이버 증권 업종·테마·시세 수집
- `build_html.py`: 20개 섹터 분류 및 단독 실행형 `index.html` 생성
- `index.html`: GitHub Pages로 배포되는 인터랙티브 웹 페이지
- `.github/workflows/update.yml`: 평일 16:00 KST 자동 업데이트 워크플로
