"""The comparison table (table.yaml), loaded once, and what can be read off it.

Everything here is ids: "judaism", "synagogue", "pesach". The words are the
teacher's dialogs.
"""
from os.path import dirname, join

import yaml

with open(join(dirname(__file__), "table.yaml"), encoding="utf-8") as _f:
    TABLE = yaml.safe_load(_f)

RELIGIONS = list(TABLE["religions"])
PEOPLE = dict(TABLE["people"])
BUILDING = dict(TABLE["building"])
SYMBOL = dict(TABLE["symbol"])
SCRIPTURE = dict(TABLE["scripture"])
FESTIVALS = {r: list(f) for r, f in TABLE["festivals"].items()}
STORIES = dict(TABLE["stories"])

#: festival -> the religion or worldview it belongs to
FESTIVAL_OF = {f: r for r, fs in FESTIVALS.items() for f in fs}
#: building -> religion
BUILDING_OF = {b: r for r, b in BUILDING.items() if b}
#: symbol -> religion
SYMBOL_OF = {s: r for r, s in SYMBOL.items() if s}

#: the topics two religions are compared on in "in common or different?"
COMPARE = ["festivals", "building", "symbol", "scripture"] + [f"story_{s}" for s in STORIES]

COMMON, DIFFERENT = "common", "different"


def tells(religion: str, story: str) -> bool:
    return religion in STORIES[story]["in"]


def name_in(religion: str, story: str) -> str:
    """What the person of the story is called in that religion: "nuh" in islam."""
    return STORIES[story].get("name", {}).get(religion, story)


def compare(a: str, b: str, topic: str) -> str:
    """In common or different – read off the table.

    * festivals: both have festivals and celebrations – in common (which ones
      is the difference, and is said too)
    * building, symbol: each has its own – different
    * scripture: in common when both have holy scriptures
    * story_<s>: in common when the story is told in both
    """
    if topic == "festivals":
        return COMMON
    if topic in ("building", "symbol"):
        return DIFFERENT
    if topic == "scripture":
        return COMMON if SCRIPTURE[a] and SCRIPTURE[b] else DIFFERENT
    if topic.startswith("story_"):
        story = topic[len("story_"):]
        return COMMON if tells(a, story) and tells(b, story) else DIFFERENT
    raise KeyError(topic)


def topics_for(a: str, b: str) -> list:
    """The topics that make sense for two religions: a story only when at
    least one of them tells it."""
    return [t for t in COMPARE if not t.startswith("story_")
            or tells(a, t[len("story_"):]) or tells(b, t[len("story_"):])]
