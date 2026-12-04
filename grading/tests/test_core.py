import pandas as pd
import grading_core as g


def make(n=20):
    return pd.DataFrame({"sid": [str(i) for i in range(n)], "name": [f"s{i}" for i in range(n)],
                         "dept": "x", "mid": 30, "fin": [20 + i for i in range(n)],
                         "absent": 0, "hw": 10})


def test_attendance():
    assert [g.attendance_score(x) for x in (0, 1, 2, 3, 4, 5, 6)] == [10, 10, 8, 8, 6, 6, 0]


def test_ratio_and_rank():
    df = g.calculate(make(20))
    assert df.iloc[0]["rank"] == 1 and df.iloc[0]["total"] == df["total"].max()
    assert (df["grade"] == "A").sum() == 6
    assert (df["grade"] == "B").sum() == 8
    assert (df["grade"] == "C").sum() == 5


def test_forced_f():
    d = make(20)
    d.loc[19, "hw"] = 0
    d.loc[18, "absent"] = 7
    out = g.calculate(d).set_index("sid")
    assert out.loc["19", "grade"] == "F" and out.loc["18", "grade"] == "F"


def test_find():
    df = g.calculate(make(5))
    assert len(g.find_student(df, sid="1")) == 1
    assert len(g.find_student(df, name="s2")) == 1
    assert len(g.find_student(df)) == 0
