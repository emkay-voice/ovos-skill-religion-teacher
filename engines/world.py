"""Levels 3 and 4: religion in the world (about 14–18), and for grown-ups.

Made from world.yaml, as level 1 and 2 are made from table.yaml:

* **timeline** – which came first? Two events far enough apart to be sure.
* **branches** – Sunni, Theravada, Reform Judaism: a branch of which religion?
* **states** – state church, state religion, secular, or cooperation?
* **statements** – true or false, on freedom of religion, critique,
  extremism (level 3), how scholars work and dialogue (level 4). The hard
  topics are said soberly, with more than one view, and never so that a
  whole religion is blamed.
* **phenomena** – a myth, a ritual or a holy place? (A myth, in the study of
  religion, is a holy story – it doesn't mean untrue.)
* **spread** – where in the world do most Hindus, Christians, Jews or people
  without a religion live? Pew Research Center's figures for 2020, on a map.
"""
from os.path import dirname, join

import yaml
from ovos_teacher_core.engine import BOTH, CHOICE, VOICE, Engine, Param, Problem, Step

from ..table import FIRST, PEOPLE

with open(join(dirname(dirname(__file__)), "world.yaml"), encoding="utf-8") as _f:
    WORLD = yaml.safe_load(_f)

EVENTS = dict(WORLD["events"])
BRANCHES = dict(WORLD["branches"])
STATES = dict(WORLD["states"])
STATEMENTS = {t: dict(s) for t, s in WORLD["statements"].items()}
PHENOMENA = dict(WORLD["phenomena"])
SPREAD = dict(WORLD["spread"])
REGIONS = list(SPREAD["regions"])
#: the groups asked about – "other religions" is too many to ask about as one
GROUPS = list(SPREAD["live_in"])
#: who the people of a group are, for "where do most … live?"
PEOPLE_OF = {**{g: PEOPLE[g] for g in GROUPS if g in PEOPLE}, "unaffiliated": "unaffiliated_people"}
STATE_KINDS = ["state_church", "state_religion", "secular", "cooperation"]
PHENOMENON_KINDS = ["myth", "ritual", "holy_place"]
#: how far apart two events must be (years) to be asked which came first
APART = 150


def _choices(answer, others, rng, n=3):
    pool = sorted(o for o in others if o != answer)
    picked = rng.sample(pool, min(n - 1, len(pool))) + [answer]
    rng.shuffle(picked)
    return picked


#: a first hint that takes one wrong choice away (teacher-core picks which)
HINT = Step("hint_not_it")


class WorldEngine(Engine):
    voice_fit = VOICE
    explain_after_right = True  # the other side of it is said after a right answer too
    levels = []


class Timeline(WorldEngine):
    """Which came first? Said with their years, which the screen writes too."""
    id = "timeline"
    grade_from, grade_to = "g8", "g10"
    params = [Param("events", "list", choices=sorted(EVENTS))]

    def make(self, params, rng):
        pool = sorted(params["events"])
        while True:
            a, b = rng.sample(pool, 2)
            if abs(EVENTS[a]["year"] - EVENTS[b]["year"]) >= APART:
                return self.problem(a, b)

    def problem(self, a, b) -> Problem:
        first = a if EVENTS[a]["year"] < EVENTS[b]["year"] else b
        data = {"a": a, "b": b, "answer": first, "choices": [a, b],
                "when_a": self.when(a), "when_b": self.when(b)}
        return Problem(question="timeline", data=data, answer=first, kind=CHOICE, choices=[a, b], display="?",
                       drawing={"scene": "timeline", "a": a, "b": b, "years": [EVENTS[a]["year"], EVENTS[b]["year"]],
                                "answer": first},
                       steps=[Step("when_both", data), Step("side_timeline", data)],
                       hints=[Step("hint_timeline", data)])


    @staticmethod
    def when(event):
        """The year as said: "~-1500" (about 1500 BCE) or "1517"."""
        e = EVENTS[event]
        return ("~" if e.get("about") else "") + str(e["year"])


class Branches(WorldEngine):
    """A branch – which religion is it part of?"""
    id = "branches"
    grade_from, grade_to = "g8", "g10"
    voice_fit = BOTH
    params = [Param("branches", "list", choices=sorted(BRANCHES))]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["branches"])), rng)

    def problem(self, branch, rng) -> Problem:
        answer = BRANCHES[branch]
        choices = _choices(answer, sorted(set(BRANCHES.values()) | set(FIRST[:5])), rng)
        data = {"branch": branch, "answer": answer, "choices": choices, "people": PEOPLE[answer]}
        return Problem(question="branch", data=data, answer=answer, kind=CHOICE, choices=choices, display="?",
                       drawing={"scene": "choose", "tiles": choices, "answer": answer},
                       steps=[Step("why_branch_" + branch, data), Step("side_branches", data)],
                       hints=[HINT])


class States(WorldEngine):
    """State and religion in a country."""
    id = "states"
    grade_from, grade_to = "g8", "g10"
    params = [Param("countries", "list", choices=sorted(STATES))]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["countries"])), rng)

    def problem(self, country, rng) -> Problem:
        answer = STATES[country]["kind"]
        choices = _choices(answer, STATE_KINDS, rng)
        data = {"country": country, "answer": answer, "choices": choices}
        return Problem(question="state", data=data, answer=answer, kind=CHOICE, choices=choices, display="?",
                       drawing={"scene": "names", "tiles": choices, "answer": answer},
                       steps=[Step("why_state_" + country, data), Step("side_states", data)],
                       hints=[HINT])


class Statements(WorldEngine):
    """True or false – a statement, and why. ``id`` is the topic."""
    params = [Param("statements", "list")]

    def __init__(self, topic: str, grade_from: str, grade_to: str):
        self.id = topic
        self.grade_from, self.grade_to = grade_from, grade_to
        self.params = [Param("statements", "list", choices=sorted(STATEMENTS[topic]))]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["statements"])))

    def problem(self, statement) -> Problem:
        answer = STATEMENTS[self.id][statement]["answer"]
        data = {"statement": statement, "answer": answer, "choices": ["true", "false"]}
        return Problem(question="statement_" + statement, data=data, answer=answer, kind=CHOICE,
                       choices=["true", "false"], display="?",
                       drawing={"scene": "names", "tiles": ["true", "false"], "answer": answer},
                       steps=[Step("why_statement_" + statement, data), Step("side_" + self.id, data)],
                       hints=[Step("hint_" + self.id, data)])


class Phenomena(WorldEngine):
    """A myth, a ritual or a holy place?"""
    id = "phenomena"
    grade_from, grade_to = "a", "a"
    params = [Param("items", "list", choices=sorted(PHENOMENA))]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["items"])))

    def problem(self, item) -> Problem:
        answer = PHENOMENA[item]["kind"]
        data = {"item": item, "answer": answer, "choices": list(PHENOMENON_KINDS)}
        return Problem(question="phenomenon", data=data, answer=answer, kind=CHOICE,
                       choices=list(PHENOMENON_KINDS), display="?",
                       drawing={"scene": "names", "tiles": list(PHENOMENON_KINDS), "answer": answer},
                       steps=[Step("why_phen_" + item, data), Step("side_phenomena", data)],
                       hints=[Step("hint_phenomena", data)])


def pct_fields(world=SPREAD["world"]) -> dict:
    """The world's shares as data fields: {"pct_christianity": 28.8, …}."""
    return {f"pct_{g}": v for g, v in world.items()}


def where(group: str) -> tuple:
    """Where most of a group live: the step key and its data – with the second
    region too when nearly as many live there (Jews: the Middle East and North
    Africa, 45.9 %, and North America, 41.2 %)."""
    live = SPREAD["live_in"][group]
    first, second = sorted(live, key=live.get, reverse=True)[:2]
    data = {"group": group, "people": PEOPLE_OF[group], "answer": first, "pct": live[first],
            "second": second, "pct_second": live[second], "pct_world": SPREAD["world"][group], **pct_fields()}
    return ("spread_where_two" if live[second] >= 0.75 * live[first] else "spread_where"), data


class Spread(WorldEngine):
    """Where in the world do most of a group live? A region with a share close
    to the answer's is never offered as a wrong choice – it wouldn't be clearly
    wrong (Jews: the Middle East and North Africa, and North America)."""
    id = "spread"
    grade_from, grade_to = "g8", "g10"
    voice_fit = BOTH
    params = [Param("groups", "list", choices=GROUPS)]

    def make(self, params, rng):
        return self.problem(rng.choice(sorted(params["groups"])), rng)

    def problem(self, group, rng) -> Problem:
        live = SPREAD["live_in"][group]
        key, data = where(group)
        answer = data["answer"]
        others = [r for r in REGIONS if r != answer and live[r] < live[answer] / 2]
        choices = _choices(answer, others, rng)
        data["choices"] = choices
        return Problem(question="spread", data=data, answer=answer, kind=CHOICE, choices=choices, display="?",
                       drawing={"scene": "world", "group": group, "shares": live, "tiles": choices, "answer": answer},
                       steps=[Step(key, data), Step("side_spread", data)],
                       hints=[HINT])


def world_engines():
    return [Timeline(), Branches(), States(),
            Statements("freedom", "g8", "g10"), Statements("critique", "g9", "g10"),
            Statements("extremism", "g9", "g10"), Spread(),
            Phenomena(), Statements("methods", "a", "a"), Statements("dialogue", "a", "a")]
