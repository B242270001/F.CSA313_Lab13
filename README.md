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

---

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

Файл: [`tests_hypothesis/test_properties.py`](tests_hypothesis/test_properties.py) — **13 шинж чанар, 6 өөр төрөл**:

| Төрөл | Шинж чанар |
|---|---|
| Гаралтын олонлог | `letter_grade ∈ {A,B,C,D,F}`, `scholarship ∈ {0,50,70,100}` |
| Монотон | `letter_grade`, `scholarship` (gpa, кредит өсөхөд буурахгүй) |
| Алдааны гэрээ | `letter_grade` 0-100 гадуур, `gpa([])`, `scholarship` gpa 0-4 гадуур, `total_score` спец мужаас гадуур → `ValueError` |
| Муж / инвариант | `0 ≤ gpa ≤ 4`, `0 ≤ total_score ≤ 100` (2 хувилбар) |
| Метаморф | `gpa(xs + xs) == gpa(xs)`, сэлгэхэд өөрчлөгдөхгүй; `total_score(att+1, …) == total + 1` |
| Загвар / oracle | `scholarship` == спецификацаас бичсэн лавлах загвар |

`total_score`-ийн оролтыг спецификацаас **өргөн** мужид (`-5..60`, талбар бүрийн заагаас +15) үүсгэсэн.

```bash
pytest tests_hypothesis --cov=calc --cov-branch
```

**Үр дүн:** `2 failed, 11 passed` — Line **100%**, Branch **100%**
([`results/hypothesis-run.txt`](results/hypothesis-run.txt))

### Олдсон сөрөг жишээнүүд (shrinking-ийн дараах хамгийн жижиг)

```
test_total_score_error_contract
    Failed: DID NOT RAISE <class 'ValueError'>
    Failing test case: att=0, lab=41, quiz1=0, quiz2=0, exam=0

test_total_score_never_exceeds_100
    assert 101 <= 100
    Failing test case: att=1, lab=50, quiz1=10, quiz2=10, exam=30
    Highest target score: 104
```

**Тайлбар:** `total_score` нь лабын оноог `lab > 50` гэж шалгадаг, спецификаци 0-40. Тиймээс
`lab=41` хүчингүй оролт `ValueError` өгөхгүй, 41 гэж буцаана (алдааны гэрээ зөрчигдөнө).
Үүний үр дагавар нь `lab` 41-50 үед нийлбэр 100-аас хэтэрч (хамгийн ихдээ 110),
"буцаах утга ҮРГЭЛЖ 0-100" инвариант зөрчигдөнө. Hypothesis `lab=41`-ийг shrink хийж
заагаас яг 1 илүү утга хүртэл багасгасан нь алдааны байрлалыг шууд харуулж байна.

**Ажиглалт:** Анх `0 ≤ total ≤ 100` инвариантыг цэвэр санамсаргүй хайлтаар (500 жишээ) ажиллуулахад
**унаагүй** — 101+ гарахын тулд 5 талбар бүгд дээд хязгаартаа ойр байх шаардлагатай, санамсаргүй
магадлал маш бага. `hypothesis.target(total)`-оор хайлтыг их нийлбэр рүү чиглүүлсний дараа л
3 удаа дараалан олдсон. Харин алдааны гэрээ (`lab=41`) шууд олдсон — шинж чанарын төрлийг зөв
сонгох нь үүсгэгчийн хүчнээс илүү чухал.
