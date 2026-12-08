"""The Religion Teacher's engines: level 1, "festivals and stories".

Every problem is made from the comparison table (table.yaml) – nothing is
written per problem. An engine knows only ids ("pesach", "judaism"); the
words are the teacher's dialogs in ``locale/``.

* **festivals** – where does pesach belong?
* **buildings** – who gathers in a mosque? Who has no holy building?
* **symbols** – who uses the star of David?
* **stories** – the same story in three religions: Noah, Abraham, Moses
* **same_or_different** – two religions and one topic: in common or different?

Whatever the question, the answer is said side by side: what it is, and how
others do it (``side_<festival>``), or what is in common *and* what is
different. The religions offered as choices are drawn at random from the
table, so no religion comes first more often than another.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..table import (BUILDING, COMMON, COMPARE, DIFFERENT, FAST, FAST_OF, FESTIVAL_OF, FESTIVALS,
                     FIRST, FOUNDERS, GOD, GOD_ANSWERS, NOT_OFFERED, PEOPLE, POSITIONS, RELIGIONS, RITE_OF,
                     SCRIPTURE, SCRIPTURE_OF, STORIES, SYMBOL, compare, name_in, tells, topics_for)

#: level 1 is for about 6–9 years (k to g3 on teacher-core's grade ladder),
#: level 2 for about 10–13 (g4 to g7)
GRADE_FROM, GRADE_TO = "k", "g7"


def _choices(answer, others, rng, n=3, item=None):
    """The answer and n-1 others, in a random order – never one that would
    also be right for ``item`` (table.yaml's not_offered)."""
    pool = sorted(o for o in others if o != answer and o not in NOT_OFFERED.get(item, ()))
    picked = rng.sample(pool, n - 1) + [answer]
    rng.shuffle(picked)
    return picked


def _hint(answer, choices, rng):
    """A first hint that takes one wrong choice away."""
    return Step("hint_not_it", {"not_it": rng.choice([c for c in choices if c != answer])})


class TableEngine(Engine):
    grade_from, grade_to = GRADE_FROM, GRADE_TO
    voice_fit = BOTH          # it works by voice; the screen shows the symbols and buildings
    levels = []               # curriculum/levels/<engine>.yaml


class Festivals(TableEngine):
    """Where does a festival belong?"""
    id = "festivals"
    params = [Param("festivals", "list", choices=sorted(FESTIVAL_OF))]

    def make(self, params, rng):
        pool = sorted({FESTIVAL_OF[f] for f in params["festivals"]})
        return self.problem(rng.choice(sorted(params["festivals"])), rng, pool)

    def problem(self, festival: str, rng, pool=FIRST) -> Problem:
        """The choices are drawn from the religions of the level's festivals."""
        answer = FESTIVAL_OF[festival]
        choices = _choices(answer, pool, rng, item=festival)
        data = {"festival": festival, "choices": choices, "answer": answer}
        return Problem(question="festival", data=data, answer=answer, kind=CHOICE, choices=choices,
                       display="?", drawing={"scene": "choose", "tiles": choices, "answer": answer},
                       steps=[Step("why_" + festival, data), Step("side_" + festival, data)],
                       hints=[_hint(answer, choices, rng)])


class Buildings(TableEngine):
    """Who gathers in a mosque? And who has no holy building at all?"""
    id = "buildings"
    params = [Param("religions", "list", choices=list(RELIGIONS))]

    def make(self, params, rng):
        pool = sorted(params["religions"])
        return self.problem(rng.choice(pool), rng, pool)

    def problem(self, religion: str, rng, pool=FIRST) -> Problem:
        building = BUILDING[religion]
        # "which one has no holy building?" – the others offered must all have one
        others = pool if building else [r for r in pool if BUILDING[r]]
        choices = _choices(religion, others, rng)
        data = {"building": building or "none", "choices": choices, "answer": religion,
                "people": PEOPLE[religion]}
        question = "building" if building else "no_building"
        return Problem(question=question, data=data, answer=religion, kind=CHOICE, choices=choices,
                       display="?", drawing={"scene": "building", "building": building, "tiles": choices, "answer": religion},
                       steps=[Step("why_building_" + (building or "none_" + religion), data),
                              Step("side_buildings", data)],
                       hints=[_hint(religion, choices, rng)])


class Symbols(TableEngine):
    """Who uses this symbol? It is drawn on the board, and said."""
    id = "symbols"
    params = [Param("religions", "list", choices=list(RELIGIONS))]

    def make(self, params, rng):
        pool = sorted(r for r in params["religions"] if SYMBOL[r])
        return self.problem(rng.choice(pool), rng, pool)

    def problem(self, religion: str, rng, pool=FIRST) -> Problem:
        symbol = SYMBOL[religion]
        choices = _choices(religion, pool, rng)
        data = {"symbol": symbol, "choices": choices, "answer": religion}
        return Problem(question="symbol", data=data, answer=religion, kind=CHOICE, choices=choices,
                       display="?", drawing={"scene": "symbol", "symbol": symbol, "tiles": choices, "answer": religion},
                       steps=[Step("why_symbol_" + symbol, data), Step("side_symbols", data)],
                       hints=[_hint(religion, choices, rng)])


class Stories(TableEngine):
    """The same story in three religions.

    * ``third``: the story is told in two religions – which is the third?
    * ``name``: in islam the person has another name – which?
    """
    id = "stories"
    params = [Param("stories", "list", choices=sorted(STORIES)),
              Param("asks", "list", default=["third"], choices=["third", "name"])]

    def make(self, params, rng):
        story = rng.choice(sorted(params["stories"]))
        return self.problem(story, rng.choice(sorted(params["asks"])), rng)

    def problem(self, story: str, ask: str, rng) -> Problem:
        tellers = list(STORIES[story]["in"])
        if ask == "name":
            answer = name_in("islam", story)
            names = [name_in("islam", s) for s in STORIES]
            choices = _choices(answer, names, rng)
            data = {"story": story, "choices": choices, "answer": answer}
            drawing = {"scene": "names", "tiles": choices, "answer": answer}
        else:
            answer = rng.choice(tellers)
            a, b = [t for t in tellers if t != answer]
            choices = _choices(answer, [r for r in FIRST if not tells(r, story)] + [answer], rng)
            data = {"story": story, "a": a, "b": b, "in_a": a, "in_b": b, "choices": choices, "answer": answer}
            drawing = {"scene": "choose", "tiles": choices, "answer": answer}
        return Problem(question="story_" + ask, data=data, answer=answer, kind=CHOICE, choices=choices,
                       display="?", drawing=drawing,
                       steps=[Step("story_" + story, data), Step("where_" + story, data),
                              Step("diff_" + story, data)],
                       hints=[_hint(answer, choices, rng)])


class SameOrDifferent(TableEngine):
    """Two religions and one topic: in common, or different? The answer is
    read off the table, and both are always said – what is in common and
    what is different."""
    id = "same_or_different"
    params = [Param("topics", "list", choices=list(COMPARE)),
              Param("religions", "list", default=list(FIRST), choices=RELIGIONS + POSITIONS)]

    def make(self, params, rng):
        for _ in range(200):
            a, b = rng.sample(sorted(params["religions"]), 2)
            topics = [t for t in topics_for(a, b) if t in params["topics"]]
            if topics:
                return self.problem(a, b, rng.choice(topics))
        raise ValueError(f"{self.id}: no topic fits {params['topics']}")

    def problem(self, a: str, b: str, topic: str) -> Problem:
        answer = compare(a, b, topic)
        data = {"a": a, "b": b, "in_a": a, "in_b": b, "theme": topic, "answer": answer,
                "people_a": PEOPLE[a], "people_b": PEOPLE[b]}
        common, different = self.sides(a, b, topic, answer, data)
        # the answer's side first, then the other side
        steps = common + different if answer == COMMON else different + common
        return Problem(question="same_or_different", data=data, answer=answer, kind=CHOICE,
                       choices=[COMMON, DIFFERENT], display="?",
                       drawing={"scene": "venn", "a": a, "b": b, "answer": answer},
                       steps=steps, hints=[Step("hint_compare", data)])

    @staticmethod
    def sides(a, b, topic, answer, data):
        """([what is in common], [what is different]) – always both."""
        if topic == "festivals":
            d = {**data, "festivals_a": FESTIVALS[a], "festivals_b": FESTIVALS[b]}
            return [Step("both_festivals", d)], [Step("each_festivals", d)]
        if topic == "building":
            d = {**data, "building_a": BUILDING[a], "building_b": BUILDING[b]}
            none = a if not BUILDING[a] else b if not BUILDING[b] else None
            if none:
                other = b if none == a else a
                d = {**d, "none": none, "other": other, "people_none": PEOPLE[none], "people_other": PEOPLE[other],
                     "building_other": BUILDING[other]}
                return [Step("both_meet", d)], [Step("each_building_none_" + none, d)]
            return [Step("both_meet", d)], [Step("each_building", d)]
        if topic == "symbol":
            d = {**data, "symbol_a": SYMBOL[a], "symbol_b": SYMBOL[b]}
            return [Step("both_symbol", d)], [Step("each_symbol", d)]
        if topic == "scripture":
            d = {**data, "book_a": SCRIPTURE[a], "book_b": SCRIPTURE[b]}
            if answer == COMMON:
                pair = "_".join(r for r in RELIGIONS if r in (a, b))
                key = "each_scripture_" + pair if pair == "judaism_christianity" else "each_scripture"
                return [Step("both_scripture", d)], [Step(key, d)]
            none = a if not SCRIPTURE[a] else b
            other = b if none == a else a
            d = {**d, "none": none, "other": other, "people_none": PEOPLE[none], "in_other": other,
                 "book_other": SCRIPTURE[other]}
            return [Step("both_meet", d)], [Step("each_scripture_none_" + none, d)]
        if topic == "god":
            d = {**data, "view_a": GOD[a], "view_b": GOD[b]}
            if answer == COMMON:
                # humanism and atheism: neither believes in a god, but they aren't the same
                key = "each_same_view_none" if GOD[a] == "none" else "each_same_view"
                return [Step("both_god", d)], [Step(key, d)]
            return [Step("both_ask", d)], [Step("each_god", d)]
        if topic == "fasting":
            d = {**data, "fast_a": FAST[a], "fast_b": FAST[b]}
            if answer == COMMON:
                return [Step("both_fasting", d)], [Step("each_fasting", d)]
            none = a if FAST[a] == "none" else b
            other = b if none == a else a
            d = {**d, "none": none, "people_none": PEOPLE[none], "in_other": other, "fast_other": FAST[other]}
            return [Step("both_meet", d)], [Step("each_fasting_none", d)]
        if topic == "golden_rule":
            d = {**data, "rule_a": a, "rule_b": b}
            return [Step("both_golden_rule", d)], [Step("each_golden_rule", d)]
        story = topic[len("story_"):]
        d = {**data, "story": story}
        if answer == COMMON:
            key = "each_story_islam_" + story if "islam" in (a, b) else "each_story_jc"
            return [Step("both_story", d)], [Step(key, d)]
        teller, other = (a, b) if tells(a, story) else (b, a)
        d = {**d, "teller": teller, "other": other, "in_teller": teller, "in_other": other}
        return [Step("both_meet", d)], [Step("each_story", d), Step("own_stories_" + other, d)]


# ---- level 2: what do people believe? ------------------------------------------------

class ToReligion(TableEngine):
    """Something – a holy scripture, a person, a fast, a ceremony – and the
    religion it belongs to. ``OF`` maps it to the religion, ``KIND`` names the
    question and the dialogs (``q_<kind>``, ``why_<kind>_<item>``,
    ``side_<kind>s``)."""
    OF: dict = {}
    KIND = ""

    def make(self, params, rng):
        items = sorted(params["items"])
        pool = sorted({self.OF[i] for i in items} | set(params["religions"]))
        return self.problem(rng.choice(items), rng, pool)

    def problem(self, item: str, rng, pool=FIRST) -> Problem:
        answer = self.OF[item]
        choices = _choices(answer, pool, rng, item=item)
        data = {self.KIND: item, "choices": choices, "answer": answer, "people": PEOPLE[answer]}
        return Problem(question=self.KIND, data=data, answer=answer, kind=CHOICE, choices=choices,
                       display="?", drawing={"scene": "choose", "tiles": choices, "answer": answer},
                       steps=[Step(f"why_{self.KIND}_{item}", data), Step(f"side_{self.KIND}s", data)],
                       hints=[_hint(answer, choices, rng)])


class Scriptures(ToReligion):
    """Whose holy scripture is the Guru Granth Sahib?"""
    id, KIND, OF = "scriptures", "book", SCRIPTURE_OF
    params = [Param("items", "list", choices=sorted(SCRIPTURE_OF)),
              Param("religions", "list", choices=RELIGIONS)]


class Founders(ToReligion):
    """Guru Nanak – which religion is he part of? Names only, never a picture."""
    id, KIND, OF = "founders", "founder", FOUNDERS
    params = [Param("items", "list", choices=sorted(FOUNDERS)),
              Param("religions", "list", choices=RELIGIONS)]


class Fasting(ToReligion):
    """Who keeps Yom Kippur as a fast – and Lent, Ramadan, the Bahá'í fast?"""
    id, KIND, OF = "fasting", "fast", FAST_OF
    params = [Param("items", "list", choices=sorted(FAST_OF)),
              Param("religions", "list", choices=RELIGIONS)]


class ComingOfAge(ToReligion):
    """Growing up: bar and bat mitzvah, confirmation, amrit sanchar …"""
    id, KIND, OF = "coming_of_age", "rite", RITE_OF
    params = [Param("items", "list", choices=sorted(RITE_OF)),
              Param("religions", "list", choices=RELIGIONS)]


class Gods(TableEngine):
    """God, gods, or none? Only clear answers are asked; the others are
    explained when asked about (``why_god_<religion>``)."""
    id = "gods"
    CLEAR = [r for r in RELIGIONS + POSITIONS if GOD[r] in GOD_ANSWERS]
    params = [Param("religions", "list", choices=CLEAR)]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["religions"])), rng)

    def problem(self, religion: str, rng=None) -> Problem:
        answer = GOD[religion]
        # "you can't know" is only offered where it is the answer
        choices = ["one", "none", "dont_know"] if answer == "dont_know" else ["one", "many", "none"]
        data = {"religion": religion, "people": PEOPLE[religion], "choices": choices, "answer": answer}
        return Problem(question="god", data=data, answer=answer, kind=CHOICE, choices=choices, display="?",
                       drawing={"scene": "names", "tiles": choices, "answer": answer},
                       steps=[Step("why_god_" + religion, data), Step("side_gods", data)],
                       hints=[Step("hint_not_it", {"not_it": [c for c in choices if c != answer][-1]})])


def all_engines():
    from .world import world_engines
    return [Festivals(), Buildings(), Symbols(), Stories(), SameOrDifferent(),
            Gods(), Scriptures(), Founders(), Fasting(), ComingOfAge()] + world_engines()
