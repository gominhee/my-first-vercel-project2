# 영화 추천 서비스 (장르/감정 기반)

간단한 Flask 웹앱으로, 사용자가 선택한 장르와 감정(분위기)에 맞춰 영화를 추천합니다.

## 빠른 시작 (Windows PowerShell)

```powershell
cd 0812project3
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m flask --app app.main run --port 8000 --debug
```

브라우저에서 `http://localhost:8000` 접속.

## 의존성
- Flask만 필요합니다. (pandas, numpy 제거)

## 폴더 구조

```
0812project3/
├─ app/
│  ├─ main.py                 # Flask 엔트리포인트
│  ├─ __init__.py
│  ├─ recommender/
│  │  ├─ __init__.py
│  │  ├─ data_loader.py       # CSV 로딩 및 전처리 (표준 csv 사용)
│  │  └─ recommender.py       # 간단 추천 로직 (표준 라이브러리만)
│  ├─ templates/
│  │  ├─ base.html
│  │  ├─ index.html
│  │  └─ results.html
│  └─ static/
│     └─ css/
│        └─ style.css
└─ data/
   └─ movies.csv              # 예시 데이터 (제목/장르/줄거리)
```

## 데이터 설명
- `data/movies.csv`는 최소 예시 데이터입니다. 더 많은 영화를 추가하면 추천 품질이 좋아집니다.
- 컬럼: `title,genres,overview`
  - `genres`: `Action|Adventure` 형태의 파이프(`|`) 구분자
  - `overview`: 줄거리(한국어/영문 모두 지원)

## 추천 방식(간단 버전)
- 선택한 장르와의 겹치는 비율과, 선택한 감정 키워드와 줄거리의 키워드 매칭 점수를 가중합해 상위 영화를 추천합니다.
- 감정 키워드는 한국어/영어 일부 동의어를 내장해 간단 매칭을 수행합니다.

## 커스터마이징
- 감정 키워드 확장: `app/recommender/recommender.py`의 `EMOTION_KEYWORDS` 수정
- 가중치 조정: 동일 파일의 `GENRE_WEIGHT`, `EMOTION_WEIGHT` 수정
- 데이터 확장: `data/movies.csv`에 행 추가

## 문제 해결
- Python 3.13 환경에서도 동작하도록 무거운 과학 연산 패키지를 제거했습니다. 가상환경 활성화 후 실행하세요.
