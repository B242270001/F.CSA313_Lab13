# Лаборатори №13: Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

**Хичээл:** F.CSA313 — Программ хангамжийн чанарын баталгаа ба тест (2026)
**Оюутан:** А.Төгөлдөр (B242270001), ШУТИС, Software Engineering

Бай модуль: [`calc.py`](calc.py) — `letter_grade`, `gpa`, `scholarship`, `total_score`.
Спецификаци (oracle) нь модулийн толгойн docstring-д бий.

## Орчин

| Зүйл | Хувилбар |
|---|---|
| OS | Windows 11 (PowerShell / Git Bash) |
| Python | 3.12.10 (venv) |
| Pynguin | 0.48.0 |
| pytest / pytest-cov | 8.4.2 / 7.1.0 |
| Hypothesis | 6.170.35 |
| mutmut | 3.10.0 |

```powershell
py -3.12 -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python -c "import calc; print(calc.letter_grade(95))"   # A
```

> Тэмдэглэл: Windows дээр Pynguin эхний удаад `UnicodeEncodeError: 'charmap' codec can't encode` алдаагаар
> тестийн файлаа бичиж чадаагүй (calc.py доторх кирилл мессеж). `PYTHONUTF8=1` тохируулж дахин ажиллуулснаар засагдсан.

---

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

```bash
export PYNGUIN_DANGER_AWARE=1 PYTHONUTF8=1
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 120
pytest tests_pynguin -q
pytest tests_pynguin --cov=calc --cov-report=term --cov-branch
```

**Үр дүн:** 25 тест үүссэн → `23 passed, 2 xfailed`
(лог: [`results/pynguin-run.txt`](results/pynguin-run.txt), хамралт: [`results/cov-pynguin.txt`](results/cov-pynguin.txt))

| Хэмжүүр | Утга |
|---|---|
| Line coverage | **100%** (39/39 мөр) |
| Branch coverage | **100%** (30/30 салаа) |

### Үүссэн тестийн ажиглалт

```python
def test_6():
    var_8 = calc_.gpa(scores=[86.61, 1])
    assert var_8 == pytest.approx(1.5, abs=0.01, rel=0.01)
    var_19 = calc_.total_score(att=var_8, lab=False, quiz1=var_8, quiz2=var_8, exam=var_8)
    assert var_19 == pytest.approx(6.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_19, credits=var_19,
                          has_violation=complex(1919.666214, -3901.126))

def test_0():
    var_8 = calc_.gpa(scores=[True, 70])
    assert var_8 == pytest.approx(1.0, abs=0.01, rel=0.01)
    ...

@pytest.mark.xfail(strict=True)
def test_24():
    ...
    calc_.total_score(att="rgL=4Is0G1/z", lab=complex(-3395.53, 1894.968), ...)
```

- **Assertion-ууд нь regression маягийн:** `assert var_19 == 6.0` гэх мэт — функцийг ажиллуулаад гарсан
  *одоогийн* утгыг л "зөв" гэж тэмдэглэдэг. Спецификацийг огт мэдэхгүй.
- **Хүний тестээс ялгаа:** нэр нь утгагүй (`test_6`, `var_8`), нэг тестэд хамааралгүй хэд хэдэн функц
  холилдсон, оролт нь бодит бус (`True`, `b"\x0f..."`, `complex(...)`, `lambda`, `{}`). Хүн бол `lab=40/41`
  гэх мэт **зааг утгыг** зориуд сонгодог бол Pynguin салаа хамрахад хангалттай *ямар нэг* утгыг сонгосон.
- `xfail(strict=True)` тестүүд нь TypeError гарсан дарааллыг "одоо ингэж унадаг" гэж бүртгэсэн.

### Асуулт: Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** 100% line + branch хамралттай байсан ч `lab`-ийн 40 < lab ≤ 50 мужийг шалгасан тест алга
(ердөө `lab=1760`, `lab=-1974.7` гэх мэт мужаас хол утгууд). Тэр мужид утга өгсөн байсан ч Pynguin
`assert total_score(...) == 95` гэж *одоогийн* (буруу) үр дүнг баталгаажуулах байсан — түүнд
"буруу" гэж хэлэх oracle байхгүй. Хайлтад суурилсан үүсгэгч хамралтыг өсгөдөг, харин алдааг
спецификацигүйгээр таних чадваргүй.
