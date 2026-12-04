import numpy as np
import pandas as pd
import streamlit as st

import grading_core as g

st.set_page_config(page_title="성적 조회 시스템", page_icon="🎓", layout="centered")

# DB가 없으면 CSV로부터 자동 생성
if not g.DB_FILE.exists():
    g.build_db()
df = g.read_db()

st.title("🎓 성적 조회 시스템")

# 1) 등급별 분포 (명수 + 비율)
st.subheader("등급별 분포")
counts = df["grade"].value_counts().reindex(["A", "B", "C", "F"], fill_value=0)
dist = pd.DataFrame({"인원": counts, "비율(%)": (counts / len(df) * 100).round(1)})
st.bar_chart(counts)
st.table(dist.T)

# 2) 총점 히스토그램
st.subheader("총점 분포")
hist, edges = np.histogram(df["total"], bins=range(0, 101, 10))
labels = [f"{int(a)}~{int(b) - 1}" for a, b in zip(edges[:-1], edges[1:])]
st.bar_chart(pd.DataFrame({"인원": hist}, index=labels))

# 3) 개인 조회
st.subheader("내 성적 조회")
st.session_state.setdefault("sid", "")
st.session_state.setdefault("name", "")
st.session_state.setdefault("result", None)


def do_search():
    found = g.find_student(df, st.session_state.sid, st.session_state.name)
    st.session_state.result = found if len(found) else "none"
    if len(found):
        st.session_state.msg = g.encouragement(found.iloc[0]["grade"])


def reset():
    st.session_state.sid = ""
    st.session_state.name = ""
    st.session_state.result = None


c1, c2 = st.columns(2)
c1.text_input("학번", key="sid")
c2.text_input("이름", key="name")
st.caption("학번 또는 이름 중 하나만 입력해도 조회됩니다.")
st.button("조회", on_click=do_search, type="primary")

res = st.session_state.result
if isinstance(res, str):
    st.warning("해당하는 학생이 없습니다. 학번/이름을 다시 확인해 주세요.")
elif res is not None:
    show = res[["sid", "name", "mid", "fin", "att", "hw", "total", "rank", "grade"]]
    show.columns = ["학번", "이름", "중간", "기말", "출석", "과제", "총점", "순위", "등급"]
    st.table(show.reset_index(drop=True))
    st.success(st.session_state.msg)
    st.button("조회 완료", on_click=reset)
