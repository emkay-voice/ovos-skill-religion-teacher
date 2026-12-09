"""The comparison table (table.yaml), loaded once, and what can be read off it.

Everything here is ids: "judaism", "synagogue", "pesach". The words are the
teacher's dialogs.
"""
from os.path import dirname, join

import yaml

with open(join(dirname(__file__), "table.yaml"), encoding="utf-8") as _f:
    TABLE = yaml.safe_load(_f)

RELIGIONS = list(TABLE["religions"])
#: level 1's six; level 2 brings in the rest
FIRST = list(TABLE["first"])
#: atheism and agnosticism: an answer about God, not a tradition – only in GOD
POSITIONS = list(TABLE["positions"])
PEOPLE = dict(TABLE["people"])
BUILDING = dict(TABLE["building"])
SYMBOL = dict(TABLE["symbol"])
SCRIPTURE = dict(TABLE["scripture"])
FESTIVALS = {r: list(f) for r, f in TABLE["festivals"].items()}
#: one more each: in the calendar and the answers, not in the lessons
MORE_FESTIVALS = {r: list(f) for r, f in TABLE["more_festivals"].items()}
STORIES = dict(TABLE["stories"])
GOD = dict(TABLE["god"])
FOUNDERS = dict(TABLE["founders"])
FAST = dict(TABLE["fast"])
COMING_OF_AGE = dict(TABLE["coming_of_age"])
GOLDEN_RULE = list(TABLE["golden_rule"])
#: item -> religions never offered as a wrong choice for it (they wouldn't be wrong)
NOT_OFFERED = {k: list(v) for k, v in TABLE["not_offered"].items()}

#: festival -> the religion or worldview it belongs to
FESTIVAL_OF = {f: r for r, fs in FESTIVALS.items() for f in fs}
#: a festival only in the calendar and the answers -> its religion
MORE_OF = {f: r for r, fs in MORE_FESTIVALS.items() for f in fs}
#: building -> religion
BUILDING_OF = {b: r for r, b in BUILDING.items() if b}
#: symbol -> religion
SYMBOL_OF = {s: r for r, s in SYMBOL.items() if s}
#: scripture -> religion
SCRIPTURE_OF = {b: r for r, b in SCRIPTURE.items() if b}
#: a fast many keep -> religion
FAST_OF = {f: r for r, f in FAST.items() if f not in ("none", "varies")}
#: a coming-of-age ceremony -> religion
RITE_OF = {c: r for r, c in COMING_OF_AGE.items() if c not in ("none", "varies")}
#: the clear answers about God, the only ones asked about
GOD_ANSWERS = ["one", "many", "none", "dont_know"]

#: the topics two religions are compared on in "in common or different?"
COMPARE = (["festivals", "building", "symbol", "scripture"] + [f"story_{s}" for s in STORIES]
           + ["god", "fasting", "golden_rule"])

COMMON, DIFFERENT = "common", "different"


def tells(religion: str, story: str) -> bool:
    return religion in STORIES[story]["in"]


def name_in(religion: str, story: str) -> str:
    """What the person of the story is called in that religion: "nuh" in islam."""
    return STORIES[story].get("name", {}).get(religion, story)


def known(religion: str, topic: str) -> bool:
    """Can this topic be said in one word for this religion? Indigenous
    religions are too many to have one festival or sign; "it depends"
    answers about God or fasting aren't compared; the stories are compared
    among the first six only (Bahá'í writings, for one, know Abraham too)."""
    if topic == "festivals":
        return bool(FESTIVALS.get(religion))
    if topic == "symbol":
        return bool(SYMBOL.get(religion))
    if topic in ("building", "scripture"):
        return religion in BUILDING and religion != "indigenous"
    if topic.startswith("story_"):
        return religion in FIRST
    if topic == "god":
        return GOD.get(religion) in GOD_ANSWERS
    if topic == "fasting":
        return FAST.get(religion) not in (None, "varies")
    if topic == "golden_rule":
        return religion in GOLDEN_RULE
    raise KeyError(topic)


def compare(a: str, b: str, topic: str) -> str:
    """In common or different – read off the table.

    * festivals: both have festivals and celebrations – in common (which ones
      is the difference, and is said too)
    * building, symbol: each has its own – different
    * scripture: in common when both have holy scriptures
    * story_<s>: in common when the story is told in both
    * god: in common when both answer the same (one God, many, none …)
    * fasting: in common when both have a fast many keep
    * golden_rule: in common – said in their own words
    """
    if topic in ("festivals", "golden_rule"):
        return COMMON
    if topic in ("building", "symbol"):
        return DIFFERENT
    if topic == "scripture":
        return COMMON if SCRIPTURE[a] and SCRIPTURE[b] else DIFFERENT
    if topic == "god":
        return COMMON if GOD[a] == GOD[b] else DIFFERENT
    if topic == "fasting":
        return COMMON if FAST[a] != "none" and FAST[b] != "none" else DIFFERENT
    if topic.startswith("story_"):
        story = topic[len("story_"):]
        return COMMON if tells(a, story) and tells(b, story) else DIFFERENT
    raise KeyError(topic)


def topics_for(a: str, b: str) -> list:
    """The topics that make sense for two religions: both known, and a story
    only when at least one of them tells it."""
    out = []
    for t in COMPARE:
        if not (known(a, t) and known(b, t)):
            continue
        if t.startswith("story_") and not (tells(a, t[6:]) or tells(b, t[6:])):
            continue
        if t == "fasting" and FAST[a] == FAST[b] == "none":
            continue            # two that don't fast: nothing to say side by side
        out.append(t)
    return out
