# grading — 성적 조회 시스템

CSV 성적 → pandas 계산(출석점수/총점/순위/등급) → SQLite(`stat2030.db`) → Streamlit 조회.

## 실행
```bash
uv sync
uv run streamlit run app.py      # http://localhost:8501
uv run pytest -q                 # 테스트
```
`data/scr.csv`는 가상의 샘플 데이터입니다(실제 학생 정보 아님).
LLM 격려 메시지는 `.env`에 `FACTCHAT_API_KEY`를 넣으면 켜지고, 없으면 기본 문구를 씁니다.
