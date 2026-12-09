"""Лаб 13, Хэсэг B — Hypothesis-ээр бичсэн шинж чанарт суурилсан тестүүд.

Oracle = calc.py-гийн толгойн docstring дахь СПЕЦИФИКАЦИ.
Шинж чанарын төрлүүд (Лекц 13-ын каталог):
  [МУЖ/ИНВАРИАНТ]  гаралт тодорхой мужид байна
  [ГАРАЛТЫН ОЛОНЛОГ] гаралт зөвшөөрөгдсөн олонлогоос л гарна
  [АЛДААНЫ ГЭРЭЭ]  хүчингүй оролтод ValueError
  [МЕТАМОРФ]       оролтыг өөрчлөхөд гаралт урьдчилан мэдэгдэх байдлаар өөрчлөгдөнө
  [МОНОТОН]        оролт өсөхөд гаралт буурахгүй
  [ЗАГВАР/ORACLE]  энгийн лавлах загвартай тэнцүү
"""
import pytest
from hypothesis import given, settings, strategies as st, target

import calc

LETTERS = {"A", "B", "C", "D", "F"}
POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
SCHOLARSHIPS = {0, 50, 70, 100}

valid_scores = st.floats(min_value=0, max_value=100, allow_nan=False)
gpa_vals = st.floats(min_value=0, max_value=4, allow_nan=False)
credits_vals = st.integers(min_value=0, max_value=60)

# Спецификацийн муж (мөн ValueError шалгахын тулд ӨРГӨН муж)
SPEC = {"att": (0, 10), "lab": (0, 40), "quiz1": (0, 10), "quiz2": (0, 10), "exam": (0, 30)}
wide = st.integers(min_value=-5, max_value=60)


def _in_spec(**kw):
    return all(SPEC[k][0] <= v <= SPEC[k][1] for k, v in kw.items())


# ---------------------------------------------------------------- letter_grade

# [ГАРАЛТЫН ОЛОНЛОГ]
@given(score=valid_scores)
def test_letter_grade_in_valid_set(score):
    assert calc.letter_grade(score) in LETTERS


# [МОНОТОН] өндөр оноо бага үсэг авахгүй
@given(a=valid_scores, b=valid_scores)
def test_letter_grade_monotonic(a, b):
    lo, hi = sorted((a, b))
    assert POINTS[calc.letter_grade(lo)] <= POINTS[calc.letter_grade(hi)]


# [АЛДААНЫ ГЭРЭЭ] 0-100 гадуур ValueError
@given(score=st.one_of(st.floats(max_value=-0.001, allow_nan=False, allow_infinity=False),
                       st.floats(min_value=100.001, allow_nan=False, allow_infinity=False)))
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------- gpa

# [МУЖ/ИНВАРИАНТ] голч 0..4
@given(scores=st.lists(valid_scores, min_size=1, max_size=20))
def test_gpa_in_range(scores):
    assert 0 <= calc.gpa(scores) <= 4


# [МЕТАМОРФ] жагсаалтыг давхардуулах эсвэл холих нь голчийг өөрчлөхгүй
@given(scores=st.lists(valid_scores, min_size=1, max_size=20), data=st.data())
def test_gpa_metamorphic_duplicate_and_permute(scores, data):
    base = calc.gpa(scores)
    assert calc.gpa(scores + scores) == pytest.approx(base)
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(shuffled) == pytest.approx(base)


# [АЛДААНЫ ГЭРЭЭ] хоосон жагсаалт
def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


# ----------------------------------------------------------------- scholarship

# [ГАРАЛТЫН ОЛОНЛОГ] + [ЗАГВАР/ORACLE]
@given(g=gpa_vals, c=credits_vals, v=st.booleans())
def test_scholarship_matches_spec_model(g, c, v):
    expected = (0 if v else 100 if g >= 3.8 and c >= 15 else 70 if g >= 3.4 and c >= 12
                else 50 if g >= 3.0 else 0)
    result = calc.scholarship(g, c, v)
    assert result in SCHOLARSHIPS
    assert result == expected


# [МОНОТОН] gpa ба кредит өсөхөд тэтгэлэг буурахгүй (зөрчилгүй үед)
@given(g1=gpa_vals, g2=gpa_vals, c1=credits_vals, c2=credits_vals)
def test_scholarship_monotonic(g1, g2, c1, c2):
    lo_g, hi_g = sorted((g1, g2))
    lo_c, hi_c = sorted((c1, c2))
    assert calc.scholarship(lo_g, lo_c, False) <= calc.scholarship(hi_g, hi_c, False)


# [АЛДААНЫ ГЭРЭЭ] gpa 0-4, credits 0+ гадуур
@given(g=st.one_of(st.floats(max_value=-0.01, allow_nan=False, allow_infinity=False),
                   st.floats(min_value=4.01, allow_nan=False, allow_infinity=False)),
       c=credits_vals)
def test_scholarship_invalid_gpa_raises(g, c):
    with pytest.raises(ValueError):
        calc.scholarship(g, c, False)


# ----------------------------------------------------------------- total_score
# ӨРГӨН муж (-5..60) — спецификацийн заагаас гадуурх утга ч үүснэ.

# [МУЖ/ИНВАРИАНТ] "Буцаах утга ҮРГЭЛЖ 0-100 хооронд"
@given(att=wide, lab=wide, quiz1=wide, quiz2=wide, exam=wide)
@settings(max_examples=500)
def test_total_score_always_0_to_100(att, lab, quiz1, quiz2, exam):
    try:
        total = calc.total_score(att, lab, quiz1, quiz2, exam)
    except ValueError:
        return
    assert 0 <= total <= 100


# [МУЖ/ИНВАРИАНТ] талбар бүрийг өөрийн заагаас +15 хүртэл өргөн мужид үүсгэвэл
# дээд хязгаарын зөрчил илүү амархан олдоно. target() нь хайлтыг их утга руу чиглүүлнэ.
@given(att=st.integers(-5, 25), lab=st.integers(-5, 55), quiz1=st.integers(-5, 25),
       quiz2=st.integers(-5, 25), exam=st.integers(-5, 45))
@settings(max_examples=500)
def test_total_score_never_exceeds_100(att, lab, quiz1, quiz2, exam):
    try:
        total = calc.total_score(att, lab, quiz1, quiz2, exam)
    except ValueError:
        return
    target(float(total))  # чиглүүлсэн PBT: нийлбэрийг ихэсгэх зүг рүү хайна
    assert 0 <= total <= 100


# [АЛДААНЫ ГЭРЭЭ] спецификацийн мужаас гадуур бол ValueError, дотор бол үгүй
@given(att=wide, lab=wide, quiz1=wide, quiz2=wide, exam=wide)
@settings(max_examples=500)
def test_total_score_error_contract(att, lab, quiz1, quiz2, exam):
    kw = dict(att=att, lab=lab, quiz1=quiz1, quiz2=quiz2, exam=exam)
    if _in_spec(**kw):
        calc.total_score(**kw)  # алдаа гарах ёсгүй
    else:
        with pytest.raises(ValueError):
            calc.total_score(**kw)


# [МЕТАМОРФ] хүчинтэй оролтод нэг бүрэлдэхүүнийг +1 болгоход нийлбэр яг +1 болно
@given(att=st.integers(0, 9), lab=st.integers(0, 40), quiz1=st.integers(0, 10),
       quiz2=st.integers(0, 10), exam=st.integers(0, 30))
def test_total_score_metamorphic_increment(att, lab, quiz1, quiz2, exam):
    base = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert calc.total_score(att + 1, lab, quiz1, quiz2, exam) == base + 1
