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

---

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Туслах | Claude (Opus 5.5, Claude Code) | ChatGPT (GPT-6) |
| Хавтас | [`tests_ai1/`](tests_ai1) | [`tests_ai2/`](tests_ai2) |
| Prompt / хариуны бүртгэл | энэ README | [`prompts/`](prompts) |

Эхний prompt (хоёуланд ижил): *"Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд,
алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий."* + `calc.py`-гийн бүтэн код.

### Засварын бүртгэл (hallucination-ы жишээ)

| AI | Тест | Юу болсон | Шийдвэр |
|---|---|---|---|
| AI 1 | `test_letter_grade_rejects_string` | `"95"` (str) → `ValueError` гэж зохиосон. Специд str-ийн тухай заалт байхгүй, бодитоор `TypeError` | **ХАССАН** (hallucination) |
| AI 1 | `test_gpa_rounds_to_two_decimals` | `gpa([95,85,85]) == 3.33` — "2 оронтой тоймлоно" гэж зохиосон, бодит утга 3.333… | **ЗАССАН** → `pytest.approx(10/3)` |
| AI 1 | `test_total_score_out_of_range[lab=41]` | Унасан — **нуугдсан алдаа** | `xfail(strict=True)` |
| AI 2 | 0-р хариу | Зөвхөн кодыг илгээхэд тест бичилгүй, кодыг уншаад `lab > 50 → lab > 40` алдааг шууд заасан | бүртгэв ([ai2-response-0](prompts/ai2-response-0.md)) |
| AI 2 | 1-р хариу | Код `letter_grade` дээр тасарсан мөртлөө тайлбар нь байхгүй тестүүдийг "gpa() PASS, total_score() FAIL" гэж итгэлтэй тайлагнасан | **hallucination**, бүтэн кодыг дахин гаргуулсан ([ai2-response-1](prompts/ai2-response-1.md)) |
| AI 2 | `test_total_score_invalid_inputs[5-41-…]`, `test_total_score_invalid_lab[40.01/41/50]` | Унасан 4 тест — бүгд **нуугдсан алдаа** | `xfail(strict=True)` |
| AI 2 | давталт 2: `test_total_score_never_exceeds_100_with_maximum_other_scores` | `lab=41` үед ValueError-ийг тооцоогүй — засагдсан кодод тест ERROR болох байсан (oracle-ийн алдаа) | **ЗАССАН** → `try/except ValueError`, 40.01-50 нь `xfail` |

### Хэмжүүрээр давталт

1-р давталтын дараа хоёр багц аль аль нь **line 100%, branch 100%** хүрсэн тул coverage-д "дутуу мөр"
гарсангүй. Тиймээс 2-р давталтын prompt-д coverage харуулдаггүй дутагдлыг (дээд заагийн хүчинтэй тал,
`0-100` инвариантын хослол, truthy `has_violation`, метаморф шинж) хэлж нэмэлт тест бичүүлсэн
([`prompts/ai2-iter2-prompt.md`](prompts/ai2-iter2-prompt.md)).

| Багц | Давталт | Тест | Үр дүн | Line % | Branch % |
|---|---|---|---|---|---|
| AI 1 | 1 (түүхий) | 49 | 46 passed, 3 failed | 100 | 100 |
| AI 1 | 1 (зассан) | 48 | 47 passed, 1 xfailed | 100 | 100 |
| AI 1 | 2 | 66 | 61 passed, 5 xfailed | 100 | 100 |
| AI 2 | 1 (түүхий) | 106 | 102 passed, 4 failed | 100 | 100 |
| AI 2 | 1 (зассан) | 106 | 102 passed, 4 xfailed | 100 | 100 |
| AI 2 | 2 | 137 | 129 passed, 8 xfailed | 100 | 100 |

Давталт хамралтыг өсгөөгүй (аль хэдийн 100%) ч алдааг илрүүлэх тестийн тоог AI 1-д 1 → 5,
AI 2-т 4 → 8 болгож, "үргэлж 0-100" гэсэн инвариант зөрчлийг (нийлбэр 110 хүртэл) шууд баталсан.

### Асуулт: аль нэг AI нуугдсан алдааг олсон уу?

**Хоёулаа олсон.** Спецификаци docstring-д байсан тул AI нь "лаб 0-40" гэсэн заалтаас `lab=41`
зааг утгыг гаргаж, ValueError хүлээсэн тест бичсэн — тэр тест одоогийн кодон дээр унасан.
GPT-6 бүр тест бичихээс өмнө кодыг спецтэй харьцуулж уншаад алдааг нэрлэсэн. Спецификацигүйгээр
AI нь Pynguin шиг кодын одоогийн зан төлөвийг (`lab > 50`) л "зөв" гэж үзэж хуулах байсан:
oracle байхгүй бол "буруу"-г таних эх сурвалж байхгүй.

---

## Харьцуулалт

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? |
|---|---|---|---|
| Pynguin | 100 | 100 | **Үгүй** — regression assertion, oracle байхгүй |
| Hypothesis | 100 | 100 | **Тийм** — `lab=41` (алдааны гэрээ), `target()`-тэй үед `(1,50,10,10,30) → 101` |
| AI 1 (Claude) | 100 | 100 | **Тийм** — `lab=41` зааг утгын тест |
| AI 2 (GPT-6) | 100 | 100 | **Тийм** — `lab=40.01/41/50`, мөн кодыг уншаад шууд нэрлэсэн |

## Дүгнэлт

Дөрвөн багц бүгд line болон branch хамралтаар 100% хүрсэн боловч нуугдсан алдааг гурав нь л олсон
нь "хамралт өндөр = алдаа олдоно" гэсэн таамаг буруу гэдгийг тод харуулав. Лекц 9, 11-д үзсэнчлэн
хамралт нь мөр, салаа *ажилласан* эсэхийг хэмждэг, харин *үр дүнг зөв шалгасан* эсэхийг хэмждэггүй;
`lab > 50` нөхцөлийн хоёр салаа хоёулаа ажилласан ч `40 < lab ≤ 50` мужийг хэн ч шалгаагүй бол алдаа
далд үлдэнэ. Pynguin хамралтыг хамгийн хурдан, хүний оролцоогүй 100% болгосон ч assertion нь одоогийн
зан төлөвийг тэмдэглэдэг тул алдааг "зөв" гэж батлах эрсдэлтэй — энэ нь хуучин (legacy) кодонд
regression-ы суурь тест үүсгэхэд л тохиромжтой. Hypothesis спецификацийн шинж чанарыг шууд кодлодог
тул алдааг олсон бөгөөд shrinking нь хамгийн жижиг сөрөг жишээг (`lab=41`) гаргаж өгсөн нь алдааг
оношлоход маш үнэ цэнэтэй байв. Гэхдээ шинж чанарын төрөл ба мужийг буруу сонговол олохгүй:
цэвэр санамсаргүй "0-100 инвариант" 500 жишээнд унаагүй, `target()` нэмсний дараа л олдсон. LLM-үүд
спецификацаас зааг утгыг хурдан гаргаж, уншигдахуйц parametrize тест бичсэн ч hallucination гаргасан
(байхгүй ValueError, зохиомол тоймлол, байхгүй тестийн үр дүнг тайлагнах, ValueError-ийг тооцоогүй
oracle) тул хүн заавал ажиллуулж, шүүж засах шаардлагатай. Иймд шинэ бизнес логиктой, спецификаци
тодорхой төсөлд Hypothesis + LLM-ийн хослол (LLM зааг утгын тест, Hypothesis инвариант), спецификацигүй
legacy кодод Pynguin-ийг regression сүлжээ болгон ашиглах нь зүйтэй. Эцэст нь хамралтыг зорилго биш
доод шалгуур гэж үзээд, алдааг илрүүлэх чадварыг mutation score, oracle-ийн чанараар хэмжих хэрэгтэй.

## Бүтэц

```
calc.py                 # бай модуль (алдаатай)
requirements.txt
tests_pynguin/          # A — Pynguin-ий үүсгэсэн тест
tests_hypothesis/       # B — шинж чанарт суурилсан тест (2 нь зориуд FAIL — алдааны сөрөг жишээ)
tests_ai1/              # C — Claude (давталт 1, 2)
tests_ai2/              # C — GPT-6 (давталт 1, 2)
prompts/                # GPT-6-д өгсөн prompt, хариуны бүртгэл, засваргүй эх код
results/                # pytest / coverage гаралтууд
```
