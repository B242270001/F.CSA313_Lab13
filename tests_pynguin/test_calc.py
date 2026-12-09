#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_8 = calc_.gpa(scores=[True, 70])
    assert var_8 == pytest.approx(1.0, abs=0.01, rel=0.01)
    var_18 = calc_.total_score(
        att=var_8, lab=var_8, quiz1=var_8, quiz2=True, exam=var_8
    )
    assert var_18 == pytest.approx(5.0, abs=0.01, rel=0.01)


def test_1():
    var_0 = calc_.letter_grade(score=3.8)
    assert var_0 == "F"


def test_2():
    with pytest.raises(ValueError):
        calc_.gpa(scores=(3, -181, -3619))


def test_3():
    var_25 = calc_.scholarship(gpa_val=2.0, credits=False, has_violation=None)
    assert var_25 == 0
    var_30 = calc_.total_score(
        att=var_25, lab=var_25, quiz1=var_25, quiz2=var_25, exam=var_25
    )
    assert var_30 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=var_30)


def test_4():
    var_25 = calc_.scholarship(gpa_val=2.0, credits=False, has_violation=None)
    assert var_25 == 0


def test_5():
    var_25 = calc_.scholarship(gpa_val=3.8, credits=30, has_violation=None)
    assert var_25 == 100
    with pytest.raises(ValueError):
        calc_.total_score(
            att=-2521.63,
            lab=var_25,
            quiz1=b"\x0f\xe2\x88\x06%\x13\x17?\xaf\nd",
            quiz2=None,
            exam=var_25,
        )


def test_6():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_19 = calc_.total_score(
        att=var_8, lab=False, quiz1=var_8, quiz2=var_8, exam=var_8
    )
    assert var_19 == pytest.approx(6.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=var_19,
            credits=var_19,
            has_violation=complex(1919.666214, -3901.126),
        )


def test_7():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_19 = calc_.total_score(
        att=var_8, lab=False, quiz1=var_8, quiz2=var_8, exam=var_8
    )
    assert var_19 == pytest.approx(6.0, abs=0.01, rel=0.01)


def test_8():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x02Xd1\x1c \xcd\x01-\xae")


def test_9():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_14 = calc_.scholarship(gpa_val=var_8, credits=var_8, has_violation=var_8)
    assert var_14 == 0
    var_15 = calc_.letter_grade(score=90)
    assert var_15 == "A"


def test_10():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_8, credits=-1810, has_violation=var_8)


def test_11():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_14 = calc_.scholarship(gpa_val=var_8, credits=var_8, has_violation=var_8)
    assert var_14 == 0


def test_12():
    var_25 = calc_.scholarship(gpa_val=3.8, credits=True, has_violation=False)
    assert var_25 == 50
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_25,
            lab=var_25,
            quiz1=complex(341.369226, 1362.3426),
            quiz2=var_25,
            exam=var_25,
        )


def test_13():
    var_19 = lambda *args, **kwargs: False
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-1448.91, credits=var_19, has_violation=var_19)


def test_14():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_8, lab=var_8, quiz1=var_8, quiz2=var_8, exam=-797.4)


def test_15():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_14 = calc_.scholarship(gpa_val=var_8, credits=var_8, has_violation=var_8)
    assert var_14 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_8, lab=1760, quiz1={}, quiz2=None, exam=-768)


@pytest.mark.xfail(strict=True)
def test_16():
    var_8 = calc_.gpa(scores=b"A4S")
    assert var_8 == pytest.approx(1.3333333333333333, abs=0.01, rel=0.01)
    var_21 = calc_.scholarship
    calc_.scholarship(
        gpa_val=var_21,
        credits=var_21,
        has_violation=b"\x14\xad`\xe7\x02\xc1\x8d\xbe(\xe4sS\xdc\x16\x04\x95:H",
    )


def test_17():
    var_8 = calc_.gpa(scores={True})
    assert var_8 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_8,
            lab=-1974.7,
            quiz1={},
            quiz2=complex(728.8, 405.435291),
            exam=bytes,
        )


def test_18():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_8, lab=var_8, quiz1=var_8, quiz2=518, exam=var_8)


def test_19():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=var_8, quiz1=-1967, quiz2=var_8, exam=list)


def test_20():
    var_25 = calc_.scholarship(gpa_val=3.8, credits=True, has_violation=False)
    assert var_25 == 50
    with pytest.raises(ValueError):
        calc_.total_score(
            att=True,
            lab=False,
            quiz1=515.05,
            quiz2=complex(4476.574469, 467.66791),
            exam=var_25,
        )


def test_21():
    var_25 = calc_.scholarship(gpa_val=2.0, credits=False, has_violation=None)
    assert var_25 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_25, lab=var_25, quiz1=var_25, quiz2=True, exam=3048)


def test_22():
    var_25 = calc_.scholarship(gpa_val=3.8, credits=True, has_violation=False)
    assert var_25 == 50


def test_23():
    var_25 = calc_.scholarship(gpa_val=2.0, credits=False, has_violation=None)
    assert var_25 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_25, lab=var_25, quiz1=var_25, quiz2=-1675, exam=var_25
        )


@pytest.mark.xfail(strict=True)
def test_24():
    var_25 = calc_.scholarship(gpa_val=3.8, credits=True, has_violation=False)
    assert var_25 == 50
    var_46 = calc_.scholarship(gpa_val=3.4, credits=var_25, has_violation=False)
    assert var_46 == 70
    calc_.total_score(
        att="rgL=4Is0G1/z",
        lab=complex(-3395.53, 1894.968),
        quiz1=var_46,
        quiz2=var_46,
        exam=b"\xe1\xf5L3\xf4\x80\xad\x02\xb2>0\x7f\x7f",
    )
