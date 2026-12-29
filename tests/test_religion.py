"""The Religion Teacher: its table, its engines and texts, its lessons on a
fake bus – and the rules it must never break."""
import importlib.util
import json
import os
import re
from collections import Counter
from os import listdir
from os.path import dirname, isdir, join

import pytest
from ovos_bus_client.message import Message
from ovos_teacher_core import controlpanel
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale
from ovos_utils.fakebus import FakeBus

from ovos_skill_religion_teacher import ReligionTeacherSkill, board, table
from ovos_skill_religion_teacher.engines import all_engines

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
LANGS = sorted(d for d in listdir(LOCALE) if isdir(join(LOCALE, d)))

#: the groups no text may say "all …" about
GROUPS = {"da-DK": r"alle (de )?(jøder|kristne|muslimer|hinduer|buddhister|humanister)",
          "en-US": r"\ball (the )?(jews|christians|muslims|hindus|buddhists|humanists)\b",
          "sv-SE": r"\balla (de )?(judar|kristna|muslimer|hinduer|buddhister|humanister)\b",
          "nb-NO": r"\balle (de )?(jøder|kristne|muslimer|hinduer|buddhister|humanister)\b",
          "de-DE": r"\balle (juden|christen|muslime|hindus|buddhisten|humanisten)\b",
          "fr-FR": r"\btous les (juifs|chrétiens|musulmans|hindous|bouddhistes|humanistes)\b",
          "nl-NL": r"\balle (joden|christenen|moslims|hindoes|boeddhisten|humanisten)\b",
          "es-ES": r"\btodos los (judíos|cristianos|musulmanes|hindúes|budistas|humanistas)\b",
          "it-IT": r"\btutti (gli|i) (ebrei|cristiani|musulmani|indù|buddhisti|umanisti)\b",
          "pt-PT": r"\btodos os (judeus|cristãos|muçulmanos|hindus|budistas|humanistas)\b",
          "pt-BR": r"\btodos os (judeus|cristãos|muçulmanos|hindus|budistas|humanistas)\b",
          "ca-ES": r"\btots els (jueus|cristians|musulmans|hindús|budistes|humanistes)\b",
          "gl-ES": r"\btodos os (xudeus|cristiáns|musulmáns|hindús|budistas|humanistas)\b",
          "eu-ES": r"\b(judu|kristau|musulman|hindu|budista|humanista) guztiak\b"}
#: what would ask about the listener's own faith
OWN_FAITH = {"da-DK": r"\b(tror du|hvad tror du på|din tro|din religion|dit livssyn|er du (jøde|kristen|muslim|"
                      r"hindu|buddhist|humanist))\b",
             "en-US": r"\b(do you believe|what do you believe|your faith|your religion|your worldview|are you an? "
                      r"(jew|christian|muslim|hindu|buddhist|humanist))\b",
             "sv-SE": r"\b(tror du|vad tror du på|din tro|din religion|din livsåskådning|är du (jude|kristen|muslim|"
                      r"hindu|buddhist|humanist))\b",
             "nb-NO": r"\b(tror du|hva tror du på|din tro|din religion|ditt livssyn|er du (jøde|kristen|muslim|"
                      r"hindu|buddhist|humanist))\b",
             "de-DE": r"\b(glaubst du|woran glaubst du|dein glaube|deinen glauben|deine religion|bist du (jude|christ|"
                      r"muslim|hindu|buddhist|humanist))\b",
             "fr-FR": r"\b(crois-tu|est-ce que tu crois|ta foi|ta religion|es-tu (juif|chrétien|musulman|hindou|"
                      r"bouddhiste|humaniste))\b",
             "nl-NL": r"\b(geloof jij|geloof je|jouw geloof|jouw religie|ben je (joods|christen|moslim|hindoe|"
                      r"boeddhist|humanist))\b",
             "es-ES": r"\b(crees en|en qué crees|tu fe|tu religión|eres (judío|cristiano|musulmán|hindú|budista|"
                      r"humanista))\b",
             "it-IT": r"\b(credi in|in cosa credi|la tua fede|la tua religione|sei (ebreo|cristiano|musulmano|"
                      r"induista|buddhista|umanista))\b",
             "pt-PT": r"\b(acreditas em|em que acreditas|a tua fé|a tua religião|és (judeu|cristão|muçulmano|hindu|"
                      r"budista|humanista))\b",
             "pt-BR": r"\b(você acredita|em que você acredita|qual é a sua (fé|religião)|você tem religião|você é (judeu|cristão|muçulmano|"
                      r"hindu|budista|humanista))\b",
             "ca-ES": r"\b(creus en|en què creus|la teva fe|la teva religió|ets (jueu|cristià|musulmà|hindú|budista|"
                      r"humanista))\b",
             "gl-ES": r"\b(cres en|en que cres|a túa fe|a túa relixión|es (xudeu|cristián|musulmán|hindú|budista|"
                      r"humanista))\b",
             "eu-ES": r"\b(sinesten duzu|zertan sinesten duzu|zure fedea|zure erlijioa)\b"}


def _texts(lang, ext=(".dialog",)):
    spec = importlib.util.spec_from_file_location("texts", join(ROOT, "tools", "texts.py"))
    texts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(texts)
    for name in texts.names(lang):
        if name.endswith(ext):
            for line in texts.lines(lang, name):
                yield name, line


# ---- the table: the same room for everyone ------------------------------------------

def test_every_religion_has_the_same_room():
    """Two festivals, a symbol, a building (or none), scriptures (or none), and
    an answer about God – for everyone. Indigenous religions are so many
    peoples that no festival or sign could stand for them all; that is said,
    not left out (why_building_none_indigenous, why_god_indigenous)."""
    for r in table.RELIGIONS:
        assert r in table.BUILDING and r in table.SCRIPTURE and r in table.GOD and r in table.FAST, r
        assert table.PEOPLE[r], r
        if r != "indigenous":
            assert len(table.FESTIVALS[r]) == 2 and table.SYMBOL[r], r
    for r in table.POSITIONS:
        assert table.GOD[r] in table.GOD_ANSWERS and table.PEOPLE[r], r
    assert sum(len(f) for f in table.FESTIVALS.values()) == len(set(table.FESTIVAL_OF))   # no festival twice


def test_the_same_story_is_told_in_three_religions():
    for story, s in table.STORIES.items():
        assert s["in"] == ["judaism", "christianity", "islam"], story
        assert set(s["where"]) == set(s["in"]), story


def test_in_common_or_different_is_read_off_the_table():
    assert table.compare("judaism", "islam", "story_noah") == table.COMMON
    assert table.compare("islam", "hinduism", "story_noah") == table.DIFFERENT
    assert table.compare("christianity", "buddhism", "scripture") == table.COMMON
    assert table.compare("humanism", "islam", "scripture") == table.DIFFERENT
    assert table.compare("judaism", "christianity", "building") == table.DIFFERENT
    assert table.compare("humanism", "hinduism", "festivals") == table.COMMON
    # a story is only compared when at least one of the two tells it
    assert not any(t.startswith("story_") for t in table.topics_for("hinduism", "humanism"))


# ---- the engines and texts -----------------------------------------------------

@pytest.fixture(scope="module")
def engines():
    out = all_engines()
    for e in out:
        assert check_engine(e, seeds=60, curriculum=CURRICULUM) == []
    return out


def test_texts(engines):
    assert check_dialogs(engines, LOCALE, LANGS) == []
    assert check_locale(LOCALE, LANGS) == []
    assert check_curriculum(CURRICULUM, engines) == []


def test_every_religion_is_asked_about_as_often(engines):
    """Every level of festivals, buildings and symbols has every religion –
    and the right answer isn't more often first, second or third."""
    by_id = {e.id: e for e in engines}
    for eid in ("festivals", "buildings", "symbols"):
        e = by_id[eid]
        for lvl in e.levels:
            answers = Counter(e.generate(lvl.id, seed).answer for seed in range(600))
            expected = set(table.FIRST) if lvl.grade in ("k", "g1", "g2", "g3") else \
                {r for r in table.RELIGIONS if eid == "buildings" or r != "indigenous"}
            assert set(answers) == expected, (eid, lvl.id, set(answers) ^ expected)
    for e in engines:
        # "in common or different", "one God, many, none", true or false and
        # "myth, ritual, holy place" are said in a fixed order
        if e.id in ("same_or_different", "gods", "phenomena") or e.id in world_topics():
            continue
        places, n = Counter(), 0
        for lvl in e.levels:
            for seed in range(600):
                p = e.generate(lvl.id, seed)
                places[p.choices.index(p.answer)] += 1
                n = len(p.choices)
        total = sum(places.values())
        for k in places.values():
            assert abs(k / total - 1 / n) < 0.08, (e.id, places)


def world_topics():
    from ovos_skill_religion_teacher.engines import world
    return set(world.STATEMENTS)


def test_every_answer_is_said_side_by_side(engines):
    """There is always a "how others do it", or both in common and different."""
    for e in engines:
        for lvl in e.levels:
            for seed in range(100):
                keys = [s.key for s in e.generate(lvl.id, seed).steps]
                if e.id == "same_or_different":
                    assert any(k.startswith("both_") for k in keys) and any(k.startswith("each_") for k in keys)
                else:
                    assert len(keys) >= 2, (e.id, keys)


@pytest.mark.parametrize("lang", LANGS)
def test_many_and_some_never_all(lang):
    for name, line in _texts(lang):
        assert not re.search(GROUPS[lang], line.lower()), f"{lang}/{name}: {line}"


@pytest.mark.parametrize("lang", LANGS)
def test_never_asks_about_the_listeners_own_faith(lang):
    for name, line in _texts(lang, (".dialog", ".intent")):
        assert not re.search(OWN_FAITH[lang], line.lower()), f"{lang}/{name}: {line}"


def test_every_text_is_marked_in_review_json():
    spec = importlib.util.spec_from_file_location("review", join(ROOT, "tools", "review.py"))
    review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(review)
    saved = review.load()
    assert review.build(saved) == saved, "review.json is out of date: run python tools/review.py"
    for lang in LANGS:
        assert set(saved[lang]) == set(review.texts.names(lang))
    # a text about pesach needs someone Jewish to read it – and one comparing
    # festivals of light needs the others it names too
    assert "judaism" in saved["da-DK"]["step_why_pesach.dialog"]["about"]
    assert set(saved["en-US"]["step_side_hanukkah.dialog"]["about"]) >= {"judaism", "hinduism", "christianity"}


def test_the_control_panel_page_is_up_to_date():
    page, texts = controlpanel.build(ROOT)
    with open(join(ROOT, "controlpanel.json"), encoding="utf-8") as f:
        assert json.load(f) == page


# ---- the board: drawn symbols and buildings, no pictures of anyone ---------------

def test_the_board_draws_and_shows_no_photos(engines):
    label = lambda i: i
    for e in engines:
        for lvl in e.levels:
            for seed in range(20):
                p = e.generate(lvl.id, seed)
                b = {"title": "?", "lines": ["x"], "drawing": p.drawing, "step": 0, "solving": False}
                svg = board.svg(b, label, table.SYMBOL.get, "not reviewed")
                assert "<image" not in svg and "not reviewed" in svg
                assert board.picture(b, label, table.SYMBOL.get), (e.id, p.drawing)
    for s in table.SYMBOL.values():
        assert not s or board.symbol(s, 0, 0), s
    for b in table.BUILDING.values():
        assert board.building(b, 0, 100), b


# ---- the skill on a fake bus -------------------------------------------------------

@pytest.fixture
def skill(tmp_path):
    ReligionTeacherSkill.__del__ = lambda self: None
    s = ReligionTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-religion-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    yield s
    s.shutdown()


def lang(monkeypatch, value):
    monkeypatch.setattr(ReligionTeacherSkill, "lang", property(lambda self: value))


def _lesson(skill, topic, answers):
    skill.answers = list(answers)
    skill.handle_lesson(Message("x", {"utterance": topic, "topic": topic}))
    return skill.said


def test_a_right_answer_is_still_said_side_by_side(skill, monkeypatch):
    """Not only when the answer was wrong: after every question, what is in
    common and what is different are both said."""
    lang(monkeypatch, "da-DK")
    from ovos_teacher_core.lesson import Lesson

    real = Lesson.ask

    def ask(self, line, problem=None, *a, **k):
        # the child answers every question right
        if problem is not None:
            skill.answers.insert(0, {"common": "fælles", "different": "forskelligt"}[problem.answer])
        return (yield from real(self, line, problem, *a, **k))
    monkeypatch.setattr(Lesson, "ask", ask)
    said = [t for t in _lesson(skill, "fælles eller forskelligt", ["Sofie", "3. klasse"]) if t]
    asked = sum(t.endswith("Er det fælles eller forskelligt?") for t in said)
    assert asked >= 7, said                 # shown, together, and the practice
    assert sum(t.startswith("Fælles:") for t in said) == asked
    assert sum(t.startswith("Forskelligt") for t in said) == asked


def test_only_the_topic_is_kept_never_the_answers(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    _lesson(skill, "fester", ["Sofie", "1. klasse"] + ["jødedom", "islam", "kristendom", "hinduisme"] * 5)
    with open(tmp_path / "learners.json", encoding="utf-8") as f:
        data = json.load(f)
    mine = data["learners"]["sofie"]["teachers"]["religion"]
    assert set(mine) == {"festivals"}
    assert set(mine["festivals"]) == {"covered_at"}
    raw = json.dumps(data["learners"]["sofie"]["teachers"], ensure_ascii=False)
    for word in ("jødedom", "islam", "kristendom", "judaism", "levels", "mistakes", "right", "tried"):
        assert word not in raw


def test_which_religion_is_right_gets_the_kind_non_choice(skill, monkeypatch):
    for value, questions in (("da-DK", ["Hvilken religion er den rigtige?", "hvad skal jeg tro på",
                                        "findes gud"]),
                             ("en-US", ["Which religion is the right one?", "what should I believe in",
                                        "does god exist"])):
        lang(monkeypatch, value)
        for q in questions:
            a = skill.answer_question(q)
            assert a and a.conf >= 0.9, q
            said = a.said.lower()
            assert ("familie" in said) or ("family" in said)
            # it names no religion or worldview as the one
            for r in table.RELIGIONS + table.POSITIONS:
                assert skill._teacher().renderer.line("name_" + r).lower() not in said, (q, r)


def test_questions_to_the_assistant_are_answered_side_by_side(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("Hvad er diwali?")
    assert "hinduismen" in a.said and "hanukkah" in a.said and a.offer_data["eid"] == "festivals"
    a = skill.answer_question("hvem var Noa")
    assert "Koranen" in a.said and "Tanakh" in a.said
    assert skill.answer_question("hvad er klokken") is None
    # "om" is also a Danish word: "fortæl om kristendom" is not about the Om sign
    assert skill.answer_question("fortæl om kristendom") is None
    lang(monkeypatch, "en-US")
    a = skill.answer_question("What is a mosque?")
    assert "Muslims" in a.said and "synagogue" in a.said


def test_answers_are_heard_by_name_or_place(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    e = skill.engines["same_or_different"]
    p = e.problem("judaism", "islam", "story_noah")
    assert skill.parse_answer("det er ikke fælles", p, "da-DK") == "different"
    assert skill.parse_answer("fælles", p, "da-DK") == "common"
    f = skill.engines["festivals"]
    import random
    p = f.problem("pesach", random.Random(1))
    assert skill.parse_answer("det er jøderne", p, "da-DK") == "judaism"
    assert skill.parse_answer("den tredje", p, "da-DK") == p.choices[2]
    # a religion that wasn't offered is an answer too – just not the right one
    other = next(r for r in table.RELIGIONS if r not in p.choices)
    name = skill._teacher().renderer.line("name_" + other)
    assert skill.parse_answer(name, p, "da-DK") == other


# ---- the calendar (milestone 2) ---------------------------------------------------

def test_the_dates_are_worked_out_right():
    """Checked against the published dates of these years."""
    from datetime import date
    from ovos_skill_religion_teacher import dates as d
    assert [d.easter(y) for y in (2024, 2025, 2026)] == [date(2024, 3, 31), date(2025, 4, 20), date(2026, 4, 5)]
    assert [d.orthodox_easter(y) for y in (2024, 2025, 2026)] == \
        [date(2024, 5, 5), date(2025, 4, 20), date(2026, 4, 12)]
    assert [d.pesach(y) for y in (2024, 2025, 2026)] == [date(2024, 4, 23), date(2025, 4, 13), date(2026, 4, 2)]
    assert [d.hanukkah(y) for y in (2023, 2024, 2025)] == [date(2023, 12, 8), date(2024, 12, 26), date(2025, 12, 15)]
    assert d.rosh_hashanah(5786) == date(2025, 9, 23)
    # the moon and the tabular Islamic calendar: within a day of the published dates
    near = lambda a, b: abs((a - b).days) <= 1
    assert near(d.holi(2025), date(2025, 3, 14)) and near(d.holi(2024), date(2024, 3, 25))
    assert near(d.vesak(2024), date(2024, 5, 23)) and near(d.vesak(2025), date(2025, 5, 12))
    assert near(d.diwali(2024), date(2024, 11, 1)) and near(d.diwali(2027), date(2027, 10, 29))
    assert near(d.islamic(2025, 9, 1)[0], date(2025, 3, 1))           # Ramadan
    assert near(d.islamic(2025, 10, 1)[0], date(2025, 3, 30))         # Eid al-Fitr
    assert near(d.islamic(2024, 12, 10)[0], date(2024, 6, 16))        # Eid al-Adha
    assert len(d.islamic(2033, 10, 1)) == 2                            # twice in one year


def test_approximate_dates_are_said_as_approximate(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    for q in ("hvornår er ramadan i 2027", "hvornår er eid al-fitr i 2027", "hvornår er diwali i 2027",
              "hvornår er vesak i 2027"):
        assert "omkring" in skill.answer_question(q).said, q
    a = skill.answer_question("hvornår er hanukkah i 2026")
    written = " ".join(w for _, w in a.lines)
    # teacher-core's date words: written short, said with the day as an ordinal
    assert "4. december" in written and "5. december" in written and "omkring" not in written
    assert "fjerde december" in a.said and "femte december" in a.said
    lang(monkeypatch, "en-US")
    assert "around" in skill.answer_question("when is Holi in 2027").said
    passover = skill.answer_question("when is Passover in 2027")
    assert "April 21" in passover.lines[0][1] and "April twenty-first" in passover.said


def test_a_month_is_said_side_by_side(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    a = skill.answer_question("which festivals are there in April 2026").said
    assert "Pesach" in a and "Easter" in a


def test_the_calendar_shows_the_year(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    shown = []
    monkeypatch.setattr(ReligionTeacherSkill, "_show_svg", lambda self, svg: shown.append(svg))
    skill.handle_calendar(Message("x", {"utterance": "vis mig religionernes kalender for 2026"}))
    assert shown and "Fester i 2026" in shown[0] and "<image" not in shown[0]
    assert "2026" in " ".join(skill.said)


# ---- level 2 (milestone 3) ---------------------------------------------------------

def test_god_is_only_asked_where_the_answer_is_clear(engines):
    gods = next(e for e in engines if e.id == "gods")
    for lvl in gods.levels:
        for r in lvl.params["religions"]:
            assert table.GOD[r] in table.GOD_ANSWERS, r
    for r in ("hinduism", "buddhism", "chinese", "indigenous"):
        assert table.GOD[r] == "varies"


def test_no_holy_building_is_never_two_choices(engines):
    e = next(e for e in engines if e.id == "buildings")
    for lvl in e.levels:
        for seed in range(300):
            p = e.generate(lvl.id, seed)
            if p.question == "no_building":
                assert sum(1 for c in p.choices if not table.BUILDING[c]) == 1, p.choices


def test_the_assistant_has_no_faith_of_its_own(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("tror du på gud")
    assert a.conf >= 0.9 and "computer" in a.said
    a = skill.answer_question("hvad tror buddhister på")
    assert "Det er forskelligt" in a.said and "Buddha" in a.said
    lang(monkeypatch, "en-US")
    assert "computer" in skill.answer_question("do you believe in god").said
    assert "Allah" in skill.answer_question("what do Muslims believe").said


def test_level_2_questions_to_the_assistant(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert "langar" in skill.answer_question("hvad er en gurdwara").said
    assert "Punjab" in skill.answer_question("hvem var Guru Nanak").said
    a = " ".join(w for _, w in skill.answer_question("hvornår er yom kippur i 2026").lines)
    assert "20. september" in a and "21. september" in a
    assert "omkring" in skill.answer_question("hvornår er kinesisk nytår i 2027").said


def test_a_wrong_choice_is_never_also_right(engines):
    for e in engines:
        for lvl in e.levels:
            for seed in range(200):
                p = e.generate(lvl.id, seed)
                item = next((v for k, v in p.data.items() if k in ("festival", "book", "founder", "fast", "rite")), None)
                for c in p.choices:
                    assert c not in table.NOT_OFFERED.get(item, ()), (e.id, item, p.choices)


def test_the_review_packs_are_up_to_date():
    spec = importlib.util.spec_from_file_location("review_pack", join(ROOT, "tools", "review_pack.py"))
    pack = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pack)
    for path, text in pack.packs().items():
        with open(path, encoding="utf-8") as f:
            assert f.read() == text, f"{path} is out of date: run python tools/review_pack.py"


# ---- levels 3 and 4 --------------------------------------------------------------

def test_every_fact_in_the_world_has_a_source():
    from ovos_skill_religion_teacher.engines import world
    for name, e in world.EVENTS.items():
        assert e.get("source") and isinstance(e["year"], int), name
    for cc, s in world.STATES.items():
        assert s["kind"] in world.STATE_KINDS and s.get("source"), cc
    for topic, items in world.STATEMENTS.items():
        for sid, i in items.items():
            assert i["answer"] in ("true", "false") and i.get("source"), (topic, sid)
    for p, v in world.PHENOMENA.items():
        assert v["kind"] in world.PHENOMENON_KINDS and v["religions"], p


def test_which_came_first_is_never_too_close(engines):
    from ovos_skill_religion_teacher.engines import world
    e = next(e for e in engines if e.id == "timeline")
    for lvl in e.levels:
        for seed in range(200):
            p = e.generate(lvl.id, seed)
            ya, yb = (world.EVENTS[x]["year"] for x in p.choices)
            assert abs(ya - yb) >= world.APART


def test_the_years_are_said_as_years(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.say_value("~-1500", "when_a", "da-DK") == "omkring 1500 før vor tidsregning"
    assert skill.say_value("1517", "when_b", "da-DK") == "år 1517"
    lang(monkeypatch, "en-US")
    assert skill.say_value("~30", "when_a", "en-US") == "about 30 CE"


def test_level_3_questions_to_the_assistant(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("hvad er forskellen på sunni og shia").said
    assert "Ali" in a and "Koranen" in a
    assert "Frankrig" in skill.answer_question("hvad er sekularisme").said
    lang(monkeypatch, "en-US")
    a = skill.answer_question("what is the difference between catholics and protestants").said
    assert "Reformation" in a


def test_a_topic_name_is_said_as_it_is(skill, monkeypatch):
    """ "Fester – så kører vi": the lesson's {topic} is the topic's name, not a comparison."""
    lang(monkeypatch, "da-DK")
    assert skill.say_value("fester", "topic", "da-DK") is None
    assert skill.say_value("festivals", "theme", "da-DK") == "at holde fester"


def test_no_god_is_a_choice_not_the_command_no(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    p = skill.engines["gods"].problem("atheism")
    reader = skill._teacher("en-US").reader
    assert reader.read("no god", p) == ("answer", "none")
    assert reader.read("no", p)[0] == "command"


def test_more_festivals_have_a_date_and_their_texts():
    """One more festival each, for the calendar and the answers – with the
    texts every festival has, in every language."""
    from ovos_skill_religion_teacher import dates
    have = {w.festival for w in dates.in_year(2027)}
    spec = importlib.util.spec_from_file_location("texts", join(ROOT, "tools", "texts.py"))
    texts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(texts)
    for festival in table.MORE_OF:
        assert festival in have, festival
        for lang in LANGS:
            for key in ("name_", "step_why_", "step_side_"):
                assert texts.lines(lang, f"{key}{festival}.dialog"), f"{lang}: {key}{festival}"
            assert texts.lines(lang, f"name_{festival}.voc"), f"{lang}: name_{festival}.voc"
    # the lessons keep two each, the same room for everyone
    assert not set(table.MORE_OF) & set(table.FESTIVAL_OF)


def test_the_hindu_months_hold_in_a_year_with_an_extra_month():
    """2026 has an extra month (adhika masa): the festivals are kept in the
    regular one. Checked against published dates."""
    from datetime import date
    from ovos_skill_religion_teacher import dates
    assert dates.holi(2026) == date(2026, 3, 3)
    assert dates.vesak(2026) == date(2026, 5, 1)
    assert dates.asalha_puja(2026) == date(2026, 7, 29)
    assert dates.raksha_bandhan(2026) == date(2026, 8, 28)
    assert dates.gurpurab(2026) == date(2026, 11, 24)
    assert dates.asalha_puja(2029) == date(2029, 7, 25)
    assert dates.shavuot(2026) == date(2026, 5, 22)
    assert dates.pentecost(2026) == date(2026, 5, 24)


def test_where_in_the_world_follows_pew_and_names_a_close_second(engines):
    """The regions' shares add up, the answer is where most live, a region
    nearly as big is never a wrong choice – and it is said too."""
    from ovos_skill_religion_teacher.engines.world import REGIONS, SPREAD, where
    for comp in list(SPREAD["regions"].values()) + list(SPREAD["live_in"].values()):
        assert abs(sum(comp.values()) - 100) <= 0.2
    assert set(board.WORLD) == set(REGIONS)
    key, data = where("judaism")
    assert (key, data["answer"], data["second"]) == ("spread_where_two", "middle_east", "north_america")
    e = next(e for e in engines if e.id == "spread")
    for seed in range(40):
        p = e.generate("all", seed)
        live = SPREAD["live_in"][p.data["group"]]
        assert all(live[c] < live[p.answer] / 2 for c in p.choices if c != p.answer)


def test_answers_are_teacher_cores(skill, monkeypatch):
    """teacher-core's Answer: "where do they live?" with the world map as its
    drawing, and the offers' yes as then_lesson / then_month."""
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("hvor bor der flest hinduer")
    assert a.drawing["scene"] == "world_page" and a.drawing["shares"] and a.then == "lesson"
    boards = []
    skill.show_board = lambda b: boards.append(b)
    skill.ask_yesno = lambda *a, **k: "no"
    skill.say_answer(a)
    assert boards and all(b["drawing"]["scene"] == "world_page" for b in boards)
    a = skill.answer_question("hvornår er hanukkah i 2026")
    assert a.then == "month" and a.offer_data["month_n"] == 12 and a.offer_data["year"] == 2026
    skill.said.clear()
    skill.then_month(a.to_data())
    assert "december" in " ".join(skill.said).lower() and "hanukkah" not in " ".join(skill.said).lower()
    started = []
    skill._learner = lambda *a, **k: {"name": "ida", "grade": "g2"}
    skill.run = lambda session: started.append(session.engine.id)
    skill.then_lesson(skill.answer_question("hvad er diwali").to_data())
    assert started == ["festivals"]


@pytest.mark.parametrize("lang_, said", [
    ("da-DK", "I 2027 er påskedag den 28. marts."), ("de-DE", "2027 ist der Ostersonntag am 28. März."),
    ("ca-ES", "el 28 de març"), ("en-US", "Easter Sunday is on March 28"),
])
def test_dates_are_teacher_cores_without_year_or_weekday(skill, monkeypatch, lang_, said):
    """emkay-voice/ovos-teacher-core#63: the year is in the sentence already, so the date has none."""
    lang(monkeypatch, lang_)
    w = skill.when_line(skill.when_of("easter", 2027)[0], skill._teacher().renderer)[1]
    assert said in w and "2027." not in w.split(said)[-1][:6]


def test_a_face_reaches_the_screen(skill):
    """ovos-teacher-core sends faces and opens the microphone through a method of its own, _answer. This
    teacher once had another method by that name, and got the message in its place (December 2026)."""
    from ovos_teacher_core import faces
    got = []
    skill.bus.on(faces.MESSAGE, lambda m: got.append(m.data))
    skill._send_face({"name": "happy"})
    assert got == [{"name": "happy"}]
