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
  Only that a topic was gone through is kept (CoveredProgress) – no answers,
  no score.
* **"Which religion is the right one?"** gets the kind non-choice: people
  believe different things, and it is a good question to talk about with
  your family and others you trust.

Holy texts are referred to (book, chapter, sura), not quoted. Every text is
marked as not yet reviewed by scholars of religion and by people from the
religions themselves (review.json), and the skill doesn't go in the Emkay
store before they have been.
"""
import re
import time
from os.path import dirname, join

from ovos_teacher_core import adaptive, report
from ovos_teacher_core.engine import CHOICE
from ovos_teacher_core.lesson import Lesson, Quiz
from ovos_teacher_core.progress import Progress
from ovos_teacher_core.skill import TeacherSkill, default_parse
from ovos_teacher_core.speech import Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import board, table
from .engines import all_engines

#: the order the topics are gone through when nobody asks for one
ORDER = ["festivals", "symbols", "buildings", "stories", "same_or_different"]
#: what a question to the assistant can be about, and the topic offered afterwards
ABOUT = {**{f: "festivals" for f in table.FESTIVAL_OF},
         **{b: "buildings" for b in table.BUILDING_OF},
         **{s: "symbols" for s in table.SYMBOL_OF},
         **{s: "stories" for s in table.STORIES}}
#: a confident answer: the teacher knows these well – but every text is unreviewed
CONF_ABOUT, CONF_NO_CHOICE = 0.85, 0.95
#: ordinal words for "the first one", "the second", "the third"
ORDINALS = ("first", "second", "third")


def _norm(text: str) -> str:
    text = re.sub(r"[^\w\s]", " ", (text or "").lower().replace("-", " "))
    return f" {' '.join(text.split())} "


class CoveredProgress(Progress):
    """Progress that keeps only which topics were gone through, and when.

    Within a lesson the teacher still moves up and down the levels as usual,
    but that state lives in memory only. In the learners file this teacher's
    part is just ``{"festivals": {"covered_at": 1765000000}}`` – never an
    answer, a score or a mistake."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._scratch = {}

    def state(self, learner, teacher, engine):
        if teacher != self.owner:
            return super().state(learner, teacher, engine)
        return self._scratch.setdefault((id(learner), engine),
                                        {"level": None, "levels": {}, "mistakes": {}, "mistakes_talked": {}})

    def record(self, learner, teacher, engine, level, result, mistake=None):
        super().record(learner, teacher, engine, level, result, mistake)
        if teacher == self.owner:
            learner.setdefault("teachers", {}).setdefault(teacher, {})[engine] = {"covered_at": int(time.time())}

    def due(self, learner, teacher, now=None):
        return [] if teacher == self.owner else super().due(learner, teacher, now)

    def tried(self, learner, teacher, engine):
        if teacher != self.owner:
            return super().tried(learner, teacher, engine)
        st = self._scratch.get((id(learner), engine))
        return sum(lv["tried"] for lv in st["levels"].values()) if st else 0


class SideBySide:
    """A right answer is not the end of it: what is in common and what is
    different – or how others do it – is said every time, not only when the
    answer was wrong. Mixed into teacher-core's Lesson and Quiz."""

    def solve(self, engine, p, streak=0):
        result, mistake = yield from super().solve(engine, p, streak)
        if adaptive.is_right(result):
            self.steps(p)
        return result, mistake


class SideBySideLesson(SideBySide, Lesson):
    pass


class SideBySideQuiz(SideBySide, Quiz):
    pass


#: teacher-core's sessions, and ours that say the answer side by side
SIDE_BY_SIDE = {Lesson: SideBySideLesson, Quiz: SideBySideQuiz}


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
        # only "topic gone through" is kept (CoveredProgress)
        self.progress = CoveredProgress(self.settings.get("learners_file") or None, owner=self.teacher_id)

    def make_engines(self):
        return all_engines()

    def run(self, session):
        # teacher-core makes the lessons; ours say the answer side by side
        # also when it was right (SideBySide)
        if type(session) in SIDE_BY_SIDE:
            session.__class__ = SIDE_BY_SIDE[type(session)]
        super().run(session)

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
        if not isinstance(value, str):
            return None
        for prefix, key in (("people", "people_"), ("in_", "in_"), ("topic", "cmp_"), ("building_", "the_")):
            if field.startswith(prefix) and words.has(key + value):
                return words.line(key + value)
        if words.has("name_" + value):
            return words.line("name_" + value)
        return None

    def draw_board(self, b):
        r = self._words(self.lang)
        return board.svg(b, label=lambda i: r.line("name_" + i),
                         symbol_of=lambda i: table.SYMBOL.get(i), unreviewed=r.line("not_reviewed_mark"))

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
        found = []
        for choice in offered:
            for at, size in self._found(said, "name_" + choice, lang):
                found.append((at, size, choice))
        kept = []
        for at, size, choice in sorted(found, key=lambda f: -f[1]):
            if not any(a <= at < a + s or at <= a < at + size for a, s, _ in kept):
                kept.append((at, size, choice))
        named = {c for _, _, c in kept}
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
    def answer_question(self, utterance):
        """ "Which religion is the right one?" – the kind non-choice, always.
        "What is diwali?", "what is a synagogue?", "who was Noah?" – a short,
        describing answer said side by side, then "shall we learn more?"."""
        lang = self.lang
        said = _norm(utterance)
        r = self._teacher().renderer
        if self._found(said, "qa_which_right", lang):
            return {"answer": r.line("qa_which_right"), "conf": CONF_NO_CHOICE,
                    "offer": "qa_offer_compare", "offer_data": {}, "engine": "same_or_different"}
        if not self._found(said, "qa_what", lang):
            return None
        best, size = None, 0
        for item in ABOUT:
            for _, n in self._found(said, "name_" + item, lang):
                if n > size:
                    best, size = item, n
        if not best:
            return None
        lines = self.about(best, r)
        eid = ABOUT[best]
        return {"answer": " ".join(lines), "conf": CONF_ABOUT, "offer": "qa_offer_learn",
                "offer_data": {"topic": r.line("topic_" + eid)}, "engine": eid}

    def about(self, item: str, r) -> list:
        """What is said about a festival, building, symbol or story – the same
        lines the lessons say, so they are reviewed once."""
        if item in table.FESTIVAL_OF:
            data = {"festival": item, "answer": table.FESTIVAL_OF[item]}
            return [r.line("step_why_" + item, data), r.line("step_side_" + item, data)]
        if item in table.BUILDING_OF:
            religion = table.BUILDING_OF[item]
            data = {"building": item, "answer": religion, "people": table.PEOPLE[religion]}
            return [r.line("step_why_building_" + item, data), r.line("step_side_buildings", data)]
        if item in table.SYMBOL_OF:
            data = {"symbol": item, "answer": table.SYMBOL_OF[item]}
            return [r.line("step_why_symbol_" + item, data), r.line("step_side_symbols", data)]
        data = {"story": item}
        return [r.line("step_story_" + item, data), r.line("step_where_" + item, data)]

    def after_answer(self, data):
        """Yes to "shall we learn more?": a lesson in that topic."""
        eid = data.get("engine")
        learner = self._learner()
        if learner and eid in self.engines:
            self.run(Lesson(self._teacher(), learner, eid))
