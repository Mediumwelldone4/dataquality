# DataQuality Pro

AI 기반 데이터 품질 진단 웹 애플리케이션

## 🎯 주요 기능

- 📊 CSV/Excel 파일 분석
- 🤖 AI 기반 인사이트 생성 (OpenAI, Gemini, Claude)
- 📈 인터랙티브 데이터 시각화
- 📄 PDF 리포트 생성
- 🌐 한국어 UI 지원
- ✨ 현대적이고 직관적인 디자인

## 🚀 빠른 시작

### 로컬 개발 환경

```bash
# 1. 저장소 클론
git clone <repository-url>
cd "Data Quality"

# 2. 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 애플리케이션 실행
streamlit run streamlit_app.py

# 5. 브라우저에서 접속
# http://localhost:8501
```

### 환경 변수 설정 (선택사항)

AI 분석 기능을 사용하려면 API 키가 필요합니다:

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집하여 API 키 입력
OPENAI_API_KEY=your_key_here
GOOGLE_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
```

## 📦 배포

### Vercel 배포

1. **GitHub에 코드 푸시**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Vercel에서 프로젝트 생성**
   - [Vercel](https://vercel.com)에 로그인
   - "New Project" 클릭
   - GitHub 저장소 연결
   - 프로젝트 Import

3. **환경 변수 설정**
   - Vercel 대시보드에서 Settings > Environment Variables
   - 필요한 API 키 추가:
     - `OPENAI_API_KEY`
     - `GOOGLE_API_KEY`
     - `ANTHROPIC_API_KEY`

4. **배포**
   - 자동 배포: main 브랜치에 푸시할 때마다 자동 배포
   - 수동 배포: Vercel 대시보드에서 "Deploy" 버튼 클릭

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **Backend**: Python 3.9+
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Seaborn, Matplotlib
- **AI Integration**: OpenAI, Google Gemini, Anthropic Claude
- **PDF Generation**: ReportLab
- **Deployment**: Vercel

## 📊 데이터 품질 분석 항목

- ✅ 기본 정보 (행/열 수, 메모리 사용량)
- ✅ 결측값 분석
- ✅ 중복값 탐지
- ✅ 데이터 타입 분포
- ✅ 수치형 데이터 통계
- ✅ 범주형 데이터 분석
- ✅ 이상값(Outlier) 탐지
- ✅ 상관관계 분석
- ✅ 품질 점수 계산

## 📝 사용 방법

1. **파일 업로드**: CSV 또는 Excel 파일을 드래그 앤 드롭
2. **AI 모델 선택**: 사이드바에서 AI 모델 선택 (또는 데모 모드)
3. **분석 시작**: "데이터 품질 진단 시작" 버튼 클릭
4. **결과 확인**: 품질 점수, 차트, AI 인사이트 확인
5. **리포트 다운로드**: PDF 리포트 생성 및 다운로드

## 🔧 프로젝트 구조

```
Data Quality/
├── streamlit_app.py       # 메인 Streamlit 애플리케이션
├── backend_app.py         # Flask API 백엔드 (선택사항)
├── requirements.txt       # Python 의존성
├── vercel.json           # Vercel 배포 설정
├── runtime.txt           # Python 버전
├── .env.example          # 환경 변수 예시
├── .gitignore           # Git 제외 파일
├── README.md            # 프로젝트 문서
├── CLAUDE.md            # 개발 가이드
└── test_*.csv           # 샘플 데이터 파일
```

## 🤝 기여

이슈나 풀 리퀘스트는 언제나 환영합니다!

## 📄 라이선스

MIT License

## 📧 문의

프로젝트 관련 문의사항은 이슈를 통해 남겨주세요.

---

Made with ❤️ using Streamlit and Python
