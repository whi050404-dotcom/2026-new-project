"""성적 처리 핵심 로직: CSV/엑셀 읽기 -> 계산 -> SQLite 저장 -> 조회"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "scr.csv"
DB_FILE = BASE / "stat2030.db"


def attendance_score(absent: int) -> int:
    if absent <= 1:
        return 10
    if absent <= 3:
        return 8
    if absent <= 5:
        return 6
    return 0


def load_file(path: Path = DATA_FILE) -> pd.DataFrame:
    path = Path(path)
    if path.suffix.lower() in (".xls", ".xlsx"):
        return pd.read_excel(path)
    return pd.read_csv(path)


def calculate(df: pd.DataFrame) -> pd.DataFrame:
    """att, total, rank, grade 계산. 상위 30% A, 70% B, 95% C, 나머지 F."""
    df = df.copy()
    df["sid"] = df["sid"].astype(str)
    df["att"] = df["absent"].apply(attendance_score)
    df["total"] = df["mid"] + df["fin"] + df["att"] + df["hw"]
    # 총점 높은 순서. 동점은 파일 순서 우선(비율 상한을 지키기 위해)
    order = df.sort_values("total", ascending=False, kind="stable").index
    n = len(df)
    cut_a, cut_b, cut_c = round(n * 0.30), round(n * 0.70), round(n * 0.95)
    df["rank"] = 0
    df["grade"] = "F"
    for pos, idx in enumerate(order, start=1):
        df.loc[idx, "rank"] = pos
        if df.loc[idx, "att"] == 0 or df.loc[idx, "hw"] == 0:
            grade = "F"  # 예외 규정
        elif pos <= cut_a:
            grade = "A"
        elif pos <= cut_b:
            grade = "B"
        elif pos <= cut_c:
            grade = "C"
        else:
            grade = "F"
        df.loc[idx, "grade"] = grade
    return df.sort_values("rank").reset_index(drop=True)


def save_db(df: pd.DataFrame, db: Path = DB_FILE) -> None:
    with sqlite3.connect(db) as con:
        df.to_sql("students", con, if_exists="replace", index=False)


def build_db(data: Path = DATA_FILE, db: Path = DB_FILE) -> pd.DataFrame:
    df = calculate(load_file(data))
    save_db(df, db)
    return df


def read_db(db: Path = DB_FILE) -> pd.DataFrame:
    with sqlite3.connect(db) as con:
        return pd.read_sql("SELECT * FROM students ORDER BY rank", con)


def find_student(df: pd.DataFrame, sid: str = "", name: str = "") -> pd.DataFrame:
    """학번 또는 이름 중 하나만 입력해도 조회."""
    sid, name = sid.strip(), name.strip()
    mask = pd.Series(True, index=df.index)
    if sid:
        mask &= df["sid"].astype(str) == sid
    if name:
        mask &= df["name"] == name
    if not sid and not name:
        return df.iloc[0:0]
    return df[mask]


MESSAGES = {
    "A": ["최고예요! 꾸준한 노력이 멋진 결과로 돌아왔어요 🎉",
          "훌륭합니다! 이 기세로 다음 과목도 화이팅! 🌟",
          "대단해요! 스스로를 마음껏 칭찬해 주세요 👏"],
    "B": ["잘했어요! 조금만 더 하면 A도 보여요 💪",
          "탄탄한 실력이에요. 다음에는 더 빛날 거예요 ✨",
          "좋은 성적이에요! 꾸준함이 가장 큰 무기랍니다 😊"],
    "C": ["수고했어요! 기초는 충분히 잡혔으니 한 걸음만 더 가봐요 🌱",
          "아쉬움이 남아도 괜찮아요. 다음엔 분명 더 오를 거예요 🍀",
          "끝까지 해낸 것만으로도 값져요. 응원합니다! 🙌"],
    "F": ["이번엔 아쉬웠지만 실패가 아니라 과정이에요. 다시 도전해요 🌈",
          "힘든 시간이었죠? 다음 학기엔 꼭 더 좋은 결과가 있을 거예요 ☀️",
          "포기하지 않으면 길이 보여요. 언제든 질문하러 오세요 🤝"],
}


def encouragement(grade: str) -> str:
    """등급별 격려 메시지. FACTCHAT_API_KEY가 있으면 LLM으로 다채롭게, 없으면 기본 문구."""
    import os
    import random

    key = os.getenv("FACTCHAT_API_KEY")
    if key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=key,
                            base_url="https://factchat-cloud.mindlogic.ai/v1/gateway")
            r = client.chat.completions.create(
                model="gpt-6-luna",
                messages=[{"role": "user", "content":
                           f"대학생이 기말 성적 {grade}등급을 받았어. 한국어로 따뜻한 격려 한두 문장, 이모지 1개."}],
                timeout=10,
            )
            return r.choices[0].message.content.strip()
        except Exception:
            pass  # 실패하면 기본 문구
    return random.choice(MESSAGES[grade])
