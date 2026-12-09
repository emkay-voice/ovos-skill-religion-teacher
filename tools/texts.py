"""Every text in locale/<lang>/, by name – whether it is still a file or packed
into teacher.json (``python -m ovos_teacher_core.pack``).

A dialog in teacher.json keeps its old file name here (``step_why_pesach.dialog``),
so review.json and the review packs name the same text as before it was packed.
"""
import json
import os
from os.path import isdir, join

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALE = join(ROOT, "locale")
PACK = "teacher.json"


def langs() -> list:
    return sorted(d for d in os.listdir(LOCALE) if isdir(join(LOCALE, d)))


def _pack(lang: str) -> dict:
    try:
        with open(join(LOCALE, lang, PACK), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def names(lang: str) -> list:
    """Every text's name: the files, and the packed dialogs as <key>.dialog."""
    files = [n for n in os.listdir(join(LOCALE, lang)) if n != PACK and not isdir(join(LOCALE, lang, n))]
    return sorted(set(files) | {k + ".dialog" for k in _pack(lang)})


def lines(lang: str, name: str) -> list:
    """A text's lines, comments and blank lines left out ([] if there is none)."""
    if name.endswith(".dialog"):
        packed = _pack(lang).get(name[:-len(".dialog")])
        if packed is not None:
            return [ln.strip() for ln in packed if ln.strip() and not ln.startswith("#")]
    try:
        with open(join(LOCALE, lang, name), encoding="utf-8") as f:
            return [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    except FileNotFoundError:
        return []
