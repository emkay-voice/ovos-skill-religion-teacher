"""review.json: every text the Religion Teacher says or shows, and who has
reviewed it.

A text about a religion or worldview is reviewed when a scholar of religion
*and* someone from each religion it is about have read it:

    "da-DK": {"step_why_pesach.dialog": {
        "about": ["judaism", "christianity"],
        "scholar": {"by": null, "date": null},
        "community": {"judaism": {"by": null, "date": null},
                      "christianity": {"by": null, "date": null}}}}

What a text is about is worked out from its name (``why_pesach`` is about
Judaism) and from the religions, festivals, buildings and stories it names –
so a text that compares two religions needs both. Texts about none of them
(the intents, "fælles eller forskelligt?") need the scholar only.

    python tools/review.py           # add new texts, update "about", keep every review given
    python tools/review.py --check   # exit 1 if review.json is out of date (the tests do this)

The skill goes in the Emkay store only when every text is reviewed: the
publish workflow refuses a release before (and so does Klondike, without a
release).
"""
import importlib.util
import json
import re
import sys
from os.path import dirname, join

import yaml

ROOT = dirname(dirname(__file__))
_spec = importlib.util.spec_from_file_location("texts", join(ROOT, "tools", "texts.py"))
texts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(texts)
LOCALE = join(ROOT, "locale")
PATH = join(ROOT, "review.json")
ABOUT_TEXT = ("Every text the Religion Teacher says or shows, and who has reviewed it: a scholar of religion "
              "and someone from each religion or worldview the text is about. A text is reviewed when every "
              "one of them has a name and a date. The skill goes in the Emkay store only when every text in "
              "every language is reviewed (tools/review.py).")

with open(join(ROOT, "table.yaml"), encoding="utf-8") as _f:
    _T = yaml.safe_load(_f)
RELIGIONS = _T["religions"] + _T["positions"]
#: id -> the religions it belongs to
OWNER = {r: {r} for r in RELIGIONS}
OWNER.update({p: {r} for r, p in _T["people"].items()})
for table in ("building", "symbol", "scripture"):
    OWNER.update({v: {r} for r, v in _T[table].items() if v})
OWNER.update({f: {r} for r, fs in _T["festivals"].items() for f in fs})
OWNER.update({f: {r} for r, fs in _T["more_festivals"].items() for f in fs})
OWNER.update({p: {r} for r, p in _T["people"].items()})
for table in ("fast", "coming_of_age"):
    OWNER.update({v: {r} for r, v in _T[table].items() if v not in ("none", "varies")})
OWNER.update({p: {r} for p, r in _T["founders"].items()})
with open(join(ROOT, "world.yaml"), encoding="utf-8") as _f:
    _W = yaml.safe_load(_f)
OWNER.update({b: {r} for b, r in _W["branches"].items()})
OWNER.update({p: set(v["religions"]) for p, v in _W["phenomena"].items()})
for story, s in _T["stories"].items():
    OWNER[story] = set(s["in"])
    OWNER.update({n: {r} for r, n in s.get("name", {}).items()})


def _words(lang: str, name: str) -> list:
    return [ln.lower() for ln in texts.lines(lang, name)]


_PATTERNS = {}
_STEMS = [(re.compile(rf"(^|_){re.escape(i)}($|_)"), owners) for i, owners in OWNER.items()]


def _patterns(lang: str) -> list:
    """(pattern, owners) for what each religion, its people and its things are
    called and heard as (not name_<id>.dialog: "om" is also a Danish word – its
    .voc is careful)."""
    if lang not in _PATTERNS:
        out = []
        for i, owners in OWNER.items():
            for phrase in _words(lang, f"name_{i}.voc") + _words(lang, f"people_{i}.dialog") + \
                    _words(lang, f"in_{i}.dialog"):
                phrase = " ".join(re.sub(r"[^\w\s]", " ", phrase).split())
                # a longer word also in its other forms: "sikher" in "sikhernes"
                end = "" if len(phrase) >= 4 else r"\b"
                if phrase:
                    out.append((re.compile(rf"\b{re.escape(phrase)}{end}"), owners))
        _PATTERNS[lang] = out
    return _PATTERNS[lang]


def about(lang: str, name: str) -> list:
    """The religions and worldviews a text is about."""
    found = set()
    stem = name.rsplit(".", 1)[0]
    for pattern, owners in _STEMS:
        if pattern.search(stem):
            found |= owners
    text = " " + " ".join(_words(lang, name)) + " "
    text = re.sub(r"[^\w\s]", " ", text)
    for pattern, owners in _patterns(lang):
        if not owners <= found and pattern.search(text):
            found |= owners
    return [r for r in RELIGIONS if r in found]


def _empty():
    return {"by": None, "date": None}


def build(old: dict) -> dict:
    """review.json as it should be, keeping every review already given."""
    out = {"_about": ABOUT_TEXT}
    for lang in texts.langs():
        files = {}
        for name in texts.names(lang):
            was = (old.get(lang) or {}).get(name) or {}
            topics = about(lang, name)
            files[name] = {"about": topics,
                           "scholar": was.get("scholar") or _empty(),
                           "community": {r: (was.get("community") or {}).get(r) or _empty() for r in topics}}
        out[lang] = files
    return out


def reviewed(state: dict) -> bool:
    people = [state["scholar"]] + [state["community"][r] for r in state["about"]]
    return all(p.get("by") and p.get("date") for p in people)


def left(review: dict) -> list:
    """The texts not reviewed yet: ["da-DK/step_why_pesach.dialog", …]."""
    return [f"{lang}/{name}" for lang, files in review.items() if not lang.startswith("_")
            for name, state in files.items() if not reviewed(state)]


def load() -> dict:
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


if __name__ == "__main__":
    old = load()
    new = build(old)
    if "--check" in sys.argv:
        sys.exit(0 if new == old else "review.json is out of date: run python tools/review.py")
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(left(new))} texts not reviewed yet")
