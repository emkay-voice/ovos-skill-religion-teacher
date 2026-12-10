"""Religion Teacher: religions and worldviews, side by side.

Level 1, "festivals and stories" (about 6–9 years): festivals, the same
story in three religions, symbols and buildings – for Judaism, Christianity,
Islam, Hinduism, Buddhism and humanism. Built on ovos-teacher-core, which
does the teaching (I show you, we do one together, you practise), the
learners, the listening, the screen and the safety layer. This skill brings
the comparison table (table.yaml), the engines made from it and the texts.

The rules (claude/religion-teacher-plan.md) hold everywhere:

* **Describing, never preaching.** "Many Christians believe that …", "in
  Islam …" – never that something *is* true or false.
* **No favourite.** The same room, the same warmth and the same kind of
  example for every religion and worldview – and the choices in a question
  are drawn at random.
* **Side by side.** Every answer says how others do it, or what is in common
  *and* what is different.
* **"Many" and "some", never "all"** Muslims, Christians, Jews …
* **No pictures of prophets or holy figures**, and no photos of people – our
  own drawn symbols and buildings (board.py).
* **Never asks about the learner's own faith, and keeps nothing about it.**
  Only that a topic was gone through is kept (teacher-core's
  TopicsProgress) – no answers, no score.
* **"Which religion is the right one?"** gets the kind non-choice: people
  believe different things, and it is a good question to talk about with
  your family and others you trust.

Holy texts are referred to (book, chapter, sura), not quoted. Every text is
marked as not yet reviewed by scholars of religion and by people from the
religions themselves (review.json), and the skill doesn't go in the Emkay
store before they have been.
"""
import datetime
import re
import time
from os.path import dirname, join

from ovos_teacher_core import report, speech
from ovos_teacher_core.answer import Answer
from ovos_teacher_core.engine import CHOICE
from ovos_teacher_core.lesson import Lesson
from ovos_teacher_core.progress import TopicsProgress
from ovos_teacher_core.skill import TeacherSkill, default_parse
from ovos_teacher_core.speech import Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import board, dates, table
from .engines import all_engines
from .engines.world import BRANCHES, GROUPS, PEOPLE_OF, SPREAD, pct_fields, where

#: the order the topics are gone through when nobody asks for one
ORDER = ["festivals", "symbols", "buildings", "stories", "same_or_different",
         "gods", "scriptures", "founders", "fasting", "coming_of_age",
         "timeline", "branches", "states", "spread", "freedom", "critique", "extremism",
         "phenomena", "methods", "dialogue"]
#: what a question to the assistant can be about, and the topic offered afterwards
ABOUT = {**{f: "festivals" for f in table.FESTIVAL_OF},
         **{f: "festivals" for f in table.MORE_OF},
         **{b: "buildings" for b in table.BUILDING_OF},
         **{s: "symbols" for s in table.SYMBOL_OF},
         **{s: "stories" for s in table.STORIES},
         **{b: "scriptures" for b in table.SCRIPTURE_OF},
         **{p: "founders" for p in table.FOUNDERS},
         **{f: "fasting" for f in table.FAST_OF if f != "fasting_days"},
         **{r: "coming_of_age" for r in table.RITE_OF if r not in table.FESTIVAL_OF},
         **{b: "branches" for b in BRANCHES},
         "secular_state": "states", "freedom_of_religion": "freedom"}
#: "what is the difference between …?" – the pairs with an answer of their own
DIFFERENCES = {frozenset({"sunni", "shia"}): "qa_diff_sunni_shia",
               frozenset({"catholic", "protestant"}): "qa_diff_catholic_protestant"}
#: a confident answer: the teacher knows these well – but every text is unreviewed
CONF_ABOUT, CONF_NO_CHOICE = 0.85, 0.95
#: data fields that hold a date ("2026-12-05"), said "5. december"
DATE_FIELDS = ("date", "eve", "other")


def _vowel(words, key: str, month: str) -> str:
    """key, or key_vowel before a month that starts with a vowel where the
    language has one – Catalan says "el 5 d'abril" but "el 5 de maig"."""
    if month[:1].lower() in "aàáeèéiíïoòóuúü" and words.has(key + "_vowel"):
        return key + "_vowel"
    return key
#: what "when is …?" can be asked about: the festivals with a date, and Ramadan
WHEN = list(table.FESTIVAL_OF) + list(table.MORE_OF) + ["ramadan", "yom_kippur", "lent", "nineteen_day_fast"]
#: which religion a festival or fast in the calendar belongs to
CALENDAR_OF = {**table.FESTIVAL_OF, **table.MORE_OF, **table.FAST_OF}
#: ordinal words for "the first one", "the second", "the third"
ORDINALS = ("first", "second", "third")


def _norm(text: str) -> str:
    text = re.sub(r"[^\w\s]", " ", (text or "").lower().replace("-", " "))
    return f" {' '.join(text.split())} "


class ReligionTeacherSkill(TeacherSkill):
    teacher_id = "religion"

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: the table, the texts, the drawings
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    @property
    def locale_root(self):
        return join(dirname(__file__), "locale")

    def initialize(self):
        super().initialize()
        self.register_intent_file("calendar.intent", self.handle_calendar)
        self.register_intent_file("world.intent", self.handle_world)

    def make_progress(self, path, owner):
        # only "topic gone through" is kept – no answers, no score, no level
        return TopicsProgress(path, owner=owner)

    def make_engines(self):
        return all_engines()

    # ---- how values are said and written ---------------------------------------
    def _words(self, lang) -> Renderer:
        if not hasattr(self, "_renderers"):
            self._renderers = {}
        if lang not in self._renderers:
            self._renderers[lang] = Renderer(lang, [self.locale_root], self.say_value)
        return self._renderers[lang]

    def say_value(self, value, field, lang):
        """Ids become words: "pesach" -> "pesach", "judaism" -> "jødedom";
        ``people_*`` fields -> "jøder"; ``in_*`` -> "i jødedommen";
        ``building_*`` -> "synagogen"; a list of choices -> "jødedom, islam
        eller hinduisme", any other list -> "hanukkah og pesach"."""
        words = self._words(lang)
        if isinstance(value, list):
            names = [self.say_value(v, "", lang) or str(v) for v in value]
            if len(names) < 2:
                return names[0] if names else ""
            joint = words.line("word_or" if field == "choices" else "word_and")
            return f'{", ".join(names[:-1])} {joint} {names[-1]}'
        if field.startswith("when_") and isinstance(value, str) and re.fullmatch(r"~?-?\d+", value):
            year = int(value.lstrip("~"))
            key = ("year_about_" if value.startswith("~") else "year_") + ("bce" if year < 0 else "ce")
            return words.line(key, {"n": abs(year)})
        if field.startswith("pct") and isinstance(value, (int, float)):
            # "28,8 %" or "28.8%" – the language's own decimal mark and spacing
            n = f"{value:.1f}".rstrip("0").rstrip(".") if value % 1 else str(int(value))
            return words.line("percent", {"n": n.replace(".", words.line("decimal_mark"))})
        if not isinstance(value, str):
            return None
        if field in DATE_FIELDS and re.fullmatch(r"\d{4}-\d\d-\d\d", value):
            d = datetime.date.fromisoformat(value)
            month = words.line(f"month_{d.month}")
            return words.line(_vowel(words, "date", month), {"day": d.day, "month": month})
        for prefix, key in (("people", "people_"), ("in_", "in_"), ("theme", "cmp_"), ("building_", "the_"),
                            ("view_", "god_view_"), ("rule_", "rule_")):
            if field.startswith(prefix) and words.has(key + value):
                return words.line(key + value)
        if words.has("name_" + value):
            return words.line("name_" + value)
        return None

    def draw_board(self, b):
        r = self._words(self.lang)
        return board.svg(b, label=lambda i: r.line("name_" + i), symbol_of=self.symbol_of,
                         unreviewed=r.line("not_reviewed_mark"), pct=lambda v: self.say_value(v, "pct", self.lang))

    @staticmethod
    def symbol_of(i):
        """A religion's symbol – and for people without a religion, an empty dashed circle."""
        return "unaffiliated" if i == "unaffiliated" else table.SYMBOL.get(i)

    # ---- answers ---------------------------------------------------------------
    def _phrases(self, name, lang):
        return [p.lower() for p in (self.voc_list(name, lang) or []) if p.strip()]

    def _found(self, said: str, name: str, lang) -> list:
        """[(at, length)] of the phrases of ``name``.voc in ``said`` (normalised)."""
        out = []
        for phrase in self._phrases(name, lang):
            p = _norm(phrase)
            at = said.find(p)
            if p.strip() and at >= 0:
                out.append((at, len(p)))
        return out

    def parse_answer(self, utterance, problem, lang):
        """One of the choices: by its name ("jøderne", "det er islam",
        "forskelligt") or as the first, second or third. The longest phrase
        wins where two overlap: "ikke fælles" is different. A religion that
        wasn't among the choices is heard too, and is simply not right."""
        if problem is None or problem.kind != CHOICE:
            return default_parse(utterance, problem, lang)
        said = _norm(utterance)
        # a religion that wasn't offered is still an answer – a wrong one
        offered = list(problem.choices)
        if set(offered) <= set(table.RELIGIONS):
            offered = table.RELIGIONS
        elif set(offered) <= set(table.GOD_ANSWERS):
            offered = table.GOD_ANSWERS
        kept = speech.found(said, {c: self._phrases("name_" + c, lang) for c in offered})
        named = {c for c, _, _ in kept}
        if len(named) == 1:
            return named.pop()
        if not named:
            for i, word in enumerate(ORDINALS[:len(problem.choices)]):
                if self._found(said, word, lang):
                    return problem.choices[i]
        return None

    # ---- what to go through next ----------------------------------------------------
    def _covered(self, learner: dict) -> dict:
        return (learner or {}).get("teachers", {}).get(self.teacher_id, {})

    def choose(self, learner: dict):
        """No topic asked for: the first topic of the learner's grade not gone
        through yet, else the first of them."""
        mapped = [ref.split("/")[0] for ref in self.curriculum.levels_for(learner["grade"])]
        mine = [e for e in ORDER if e in mapped and self.can_teach(e)] or \
               [e for e in ORDER if self.can_teach(e)]
        done = self._covered(learner)
        left = [e for e in mine if e not in done]
        return (left or mine)[0], None, "lesson"

    # ---- what a parent sees: only the topics gone through ------------------------------
    def section(self, learner) -> dict:
        r = self._teacher().renderer
        done = self._covered(learner)
        topics = [{"title": r.line(f"topic_{t}"), "step": 1, "steps": 1, "full": True,
                   "last_seen": done[t].get("covered_at")} for t in ORDER if t in done]
        return {"teacher": self.teacher_id, "title": r.line("subject"), "made": int(time.time()),
                "grade": learner.get("grade"), "topics": topics}

    def handle_progress(self, message):
        learner = self._learner(ask=False)
        if not learner:
            self._say("progress_nobody")
            return
        r = self._teacher().renderer
        done = [r.line(f"topic_{t}") for t in ORDER if t in self._covered(learner)]
        if not done:
            self._say("progress_none", {"name": learner["name"]})
            return
        self._say("progress_covered", {"name": learner["name"], "topics": r.join(done)})

    def handle_panel_learners(self, message):
        r = self._teacher().renderer
        rows = []
        for name in self.progress.names():
            ln = self.progress.learner(name)
            done = [r.line(f"topic_{t}") for t in ORDER if t in self._covered(ln)]
            rows.append({"name": ln["name"], "grade": r.line(f'grade_{ln["grade"]}'),
                         "topics": ", ".join(done), "totals": ""})
        self.bus.emit(message.response({"items": rows}))

    def handle_panel_report(self, message):
        # one PDF: the same section the staff room shows – the topics gone through
        import base64
        r = self._teacher().renderer
        name = (message.data or {}).get("name")
        names = [name] if name else self.progress.names()
        learners = [ln for ln in (self.progress.learner(n) for n in names) if ln]
        data = report.staffroom_pdf([{**ln, "sections": {self.teacher_id: self.section(ln)}}
                                     for ln in learners], r)
        file = "-".join(x for x in (r.line("subject"), learners[0]["name"] if name and learners else "") if x)
        self.bus.emit(message.response({"pdf": base64.b64encode(data).decode("ascii"), "file": file or "report"}))

    # ---- questions asked of the whole assistant (OVOS common query) ----------------------
    def _answer(self, lines, conf, eid=None, title="", drawing=None, offer="qa_offer_learn") -> Answer:
        """An answer (teacher-core's Answer), and "shall we learn more about it?"
        – a lesson in ``eid`` – afterwards (then_learn)."""
        r = self._teacher().renderer
        a = Answer(title or (r.line("topic_" + eid) if eid else r.line("subject")), conf=conf, drawing=drawing)
        for line in lines:
            a.add(line)
        if eid:
            a.offer, a.then = offer, "learn"
            a.offer_data = {"topic": r.line("topic_" + eid), "eid": eid}
        return a

    def answer_question(self, utterance):
        """ "Which religion is the right one?" – the kind non-choice, always.
        "What is diwali?", "what is a synagogue?", "who was Noah?" – a short,
        describing answer said side by side, then "shall we learn more?"."""
        lang = self.lang
        said = _norm(utterance)
        r = self._teacher().renderer
        if self._found(said, "qa_which_right", lang):
            return self._answer([r.pair("qa_which_right")], CONF_NO_CHOICE, "same_or_different",
                                offer="qa_offer_compare")
        if self._found(said, "qa_you_believe", lang):
            # the assistant's own faith: it has none – it tells what people believe
            return self._answer([r.pair("qa_you_believe")], CONF_NO_CHOICE, "gods", offer="qa_offer_compare")
        found = self.when_question(said, lang, r) or self.spread_question(said, lang, r)
        if found:
            return found
        if self._found(said, "qa_believe", lang):
            best, size = None, 0
            for rel in table.RELIGIONS + table.POSITIONS:
                for _, n in self._found(said, "name_" + rel, lang):
                    if n > size:
                        best, size = rel, n
            if best:
                data = {"religion": best, "people": table.PEOPLE[best]}
                return self._answer([r.pair("step_why_god_" + best, data), r.pair("step_side_gods", data)],
                                    CONF_ABOUT, "gods")
        if self._found(said, "qa_diff", lang):
            named = {b for b in BRANCHES if self._found(said, "name_" + b, lang)}
            for pair, key in DIFFERENCES.items():
                if pair <= named:
                    return self._answer([r.pair(key)], CONF_ABOUT, "branches")
        if not self._found(said, "qa_what", lang):
            return None
        best, size = None, 0
        for item in ABOUT:
            for _, n in self._found(said, "name_" + item, lang):
                if n > size:
                    best, size = item, n
        if not best:
            return None
        title = r.pair("name_" + best)[1] if r.has("name_" + best) else ""
        return self._answer(self.about(best, r), CONF_ABOUT, ABOUT[best], title=title)

    def then_learn(self, data):
        """Yes to "shall we learn more?": a lesson in that topic."""
        eid = (data.get("offer_data") or {}).get("eid")
        learner = self._learner() if eid in self.engines else None
        if learner:
            self.run(Lesson(self._teacher(), learner, eid))

    def then_month(self, data):
        """Yes to "the other festivals that month?": they are said, side by side."""
        d = data.get("offer_data") or {}
        r = self._teacher().renderer
        self.say_answer(self._answer([self.month_line(d["year"], d["month_n"], r, but=d.get("festival"))],
                                     CONF_ABOUT, title=r.line("month_" + str(d["month_n"]))))

    def about(self, item: str, r) -> list:
        """What is said about a festival, building, symbol or story – the same
        lines the lessons say, so they are reviewed once. [(said, written)]"""
        if item in table.FESTIVAL_OF or item in table.MORE_OF:
            data = {"festival": item, "answer": CALENDAR_OF[item]}
            return [r.pair("step_why_" + item, data), r.pair("step_side_" + item, data)]
        if item in table.BUILDING_OF:
            religion = table.BUILDING_OF[item]
            data = {"building": item, "answer": religion, "people": table.PEOPLE[religion]}
            return [r.pair("step_why_building_" + item, data), r.pair("step_side_buildings", data)]
        if item in table.SYMBOL_OF:
            data = {"symbol": item, "answer": table.SYMBOL_OF[item]}
            return [r.pair("step_why_symbol_" + item, data), r.pair("step_side_symbols", data)]
        for kind, of in (("book", table.SCRIPTURE_OF), ("founder", table.FOUNDERS), ("fast", table.FAST_OF),
                         ("rite", table.RITE_OF)):
            if item in of:
                data = {kind: item, "answer": of[item], "people": table.PEOPLE[of[item]]}
                return [r.pair(f"step_why_{kind}_{item}", data), r.pair(f"step_side_{kind}s", data)]
        if item in BRANCHES:
            data = {"branch": item, "answer": BRANCHES[item]}
            return [r.pair("step_why_branch_" + item, data), r.pair("step_side_branches", data)]
        if item == "secular_state":
            return [r.pair("about_secular"), r.pair("step_side_states")]
        if item == "freedom_of_religion":
            return [r.pair("about_freedom_of_religion")]
        data = {"story": item}
        return [r.pair("step_story_" + item, data), r.pair("step_where_" + item, data)]

    # ---- the calendar: when are the festivals? -------------------------------------------
    def _year_in(self, said: str, lang) -> int:
        """The year asked about: "i 2027", "næste år" – else None (the next time it comes)."""
        m = re.search(r"\b(20\d\d)\b", said)
        if m:
            return int(m.group(1))
        this = datetime.date.today().year
        if self._found(said, "next_year", lang):
            return this + 1
        if self._found(said, "this_year", lang):
            return this
        return None

    def _month_in(self, said: str, lang):
        today = datetime.date.today()
        if self._found(said, "next_month", lang):
            return (today.month % 12) + 1
        if self._found(said, "this_month", lang):
            return today.month
        best, size = None, 0
        for n in range(1, 13):
            for _, length in self._found(said, f"month_{n}", lang):
                if length > size:
                    best, size = n, length
        return best

    def when_question(self, said: str, lang, r):
        """ "Hvornår er ramadan i år?", "when is Diwali in 2027?" – and "hvilke
        højtider er der i december?". None if it is neither."""
        if self._found(said, "qa_month", lang):
            month = self._month_in(said, lang)
            if month:
                today = datetime.date.today()
                # no year said: the next time that month comes ("næste måned" in December is January next year)
                year = self._year_in(said, lang) or (today.year if month >= today.month else today.year + 1)
                return self._answer([self.month_line(year, month, r)], CONF_ABOUT,
                                    title=f'{r.line("month_" + str(month))} {year}')
        if not self._found(said, "qa_when", lang):
            return None
        best, size = None, 0
        for item in WHEN:
            for _, n in self._found(said, "name_" + item, lang):
                if n > size:
                    best, size = item, n
        if not best:
            return None
        year = self._year_in(said, lang)
        found = self.when_of(best, year)
        lines = [self.when_line(w, r) for w in found]
        if not lines:
            return None
        a = self._answer(lines, CONF_ABOUT, title=r.pair("name_" + best)[1] if r.has("name_" + best) else "")
        day = found[0].day
        if day:
            month = r.line(f"month_{day.month}")
            a.offer, a.then = _vowel(r, "qa_offer_month", month), "month"
            a.offer_data = {"month": month, "month_n": day.month, "year": day.year, "festival": best}
        return a

    def when_of(self, festival: str, year=None) -> list:
        """The festival in ``year`` – or, with no year asked for, the next time it comes."""
        if year:
            return dates.when(festival, year)
        today = datetime.date.today()
        for y in (today.year, today.year + 1):
            found = [w for w in dates.when(festival, y) if w.day is None or w.day >= today]
            if found:
                return found[:1]
        return dates.when(festival, today.year)

    def when_line(self, w, r) -> tuple:
        """One festival's date, said with how sure it is and how it is worked out: (said, written)."""
        data = {"festival": w.festival, "year": w.day.year if w.day else "",
                "date": w.day.isoformat() if w.day else "",
                "eve": (w.day - datetime.timedelta(days=1)).isoformat() if w.day else "",
                "other": w.other.isoformat() if w.other else ""}
        if w.sure == dates.NONE:
            key = "when_none_" + w.festival
            return r.pair(key if r.has(key) else "when_none", data)
        if w.festival in ("christmas", "easter", "ramadan", "pentecost"):
            key = "when_" + w.festival
            if w.festival in ("easter", "pentecost") and w.other == w.day:
                key += "_same"
            return r.pair(key, data)
        return r.pair({"hebrew": "when_hebrew", "islamic": "when_islamic", "moon": "when_moon",
                       "sun": "when_sun", "solstice": "when_solstice", "vaisakhi": "when_vaisakhi",
                       "lent": "when_lent", "winter_solstice": "when_winter_solstice",
                       "setsubun": "when_setsubun", "winter_nights": "when_winter_nights"}
                      .get(w.method, "when_exact"), data)

    def month_line(self, year: int, month: int, r, but=None) -> tuple:
        """The festivals in a month, side by side: "I december 2026: hanukkah fra
        aftenen den 4. december og julen den 25. december." – (said, written)"""
        found = [w for w in dates.in_month(year, month) if w.festival != but]
        data = {"month": r.line(f"month_{month}"), "year": year}
        if not found:
            return r.pair(_vowel(r, "month_none_other" if but else "month_none", data["month"]), data)
        items = []
        for w in found:
            d = {"festival": w.festival, "date": w.day.isoformat(),
                 "eve": (w.day - datetime.timedelta(days=1)).isoformat()}
            key = "item_hebrew" if w.method == "hebrew" else "item_exact" if w.sure == dates.EXACT else "item_approx"
            items.append(r.line(key, d))
        return r.pair(_vowel(r, "month_other" if but else "month_list", data["month"]),
                      {**data, "items": r.join(items)})

    # ---- the world: where do they live? -------------------------------------------------
    def spread_question(self, said: str, lang, r):
        """ "Hvor bor der flest hinduer?", "how many Muslims are there in the world?"
        – Pew Research Center's figures for 2020, with the map lit up by where they live."""
        many = self._found(said, "qa_how_many", lang) and self._found(said, "qa_world", lang)
        if not many and not self._found(said, "qa_where_most", lang):
            return None
        named = [g for g in GROUPS if self._found(said, "name_" + g, lang)]
        if len(named) != 1:
            return None
        group = named[0]
        key, data = where(group)
        lines = ([r.pair("spread_how_many", data)] if many else []) + \
            [r.pair("step_" + key, data), r.pair("step_side_spread", data)]
        title, drawing = self.world(group)
        return self._answer(lines, CONF_ABOUT, "spread", title=title, drawing=drawing)

    def world(self, group=None):
        """(title, drawing): the world lit up by where ``group`` lives, or every
        region with the symbols of its big groups."""
        r = self._teacher().renderer
        if group:
            return (r.line("world_title_group", {"people": PEOPLE_OF[group]}),
                    {"scene": "world_page", "shares": SPREAD["live_in"][group], "source": r.line("spread_source")})
        return (r.line("world_title"),
                {"scene": "world_page", "regions": SPREAD["regions"], "source": r.line("spread_source")})

    def show_world(self, group=None):
        title, drawing = self.world(group)
        self._show_svg(self.draw_board({"title": title, "lines": [], "drawing": drawing, "step": -1}))

    def handle_world(self, message):
        """ "Vis religionernes verdenskort": the big groups in each region, and the world's shares said."""
        r = self._teacher().renderer
        self.show_world()
        for key in ("world_intro", "step_side_spread", "world_regions", "world_ask"):
            self.say(r.line(key, pct_fields()))

    def handle_calendar(self, message):
        """ "Vis religionernes kalender": the year on the screen – every festival
        in its month, each with its symbol – and the next three said."""
        r = self._teacher().renderer
        today = datetime.date.today()
        year = self._year_in(_norm(message.data.get("utterance", "")), self.lang) or today.year
        # the festivals – the fasts are asked about, but would crowd the year
        found = [w for w in dates.in_year(year)
                 if w.day and (w.festival in table.FESTIVAL_OF or w.festival in table.MORE_OF)]
        months = [r.line(f"month_{n}") for n in range(1, 13)]
        marks = [{"month": w.day.month, "religion": CALENDAR_OF.get(w.festival, "islam"),
                  "label": r.line("name_" + w.festival)} for w in found]
        undated = [w for w in dates.in_year(year) if not w.day]
        drawing = {"scene": "year", "months": months, "marks": marks,
                   "undated": [{"religion": table.FESTIVAL_OF[w.festival]} for w in undated],
                   "undated_text": r.line("calendar_undated", {"items": r.join(
                       [r.line("name_" + w.festival) for w in undated])})}
        b = {"title": r.line("calendar_title", {"year": year}), "lines": [], "drawing": drawing, "step": -1}
        self._show_svg(self.draw_board(b))
        self.say(r.line("calendar_intro", {"year": year}))
        # the next three from today – into next year if need be
        ahead = found + [w for w in dates.in_year(year + 1) if w.day]
        coming = [w for w in ahead if w.day >= today][:3] if year == today.year else found[:3]
        if coming:
            self.say(r.line("calendar_next"))
            for w in coming:
                self.say(self.when_line(w, r)[0])
        self.say(r.line("calendar_ask"))

