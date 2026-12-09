"""Every text in locale/<lang>/, by name – whether it is still a file or packed
into teacher.json (``python -m ovos_teacher_core.pack``).

A dialog in teacher.json keeps its old file name here (``step_why_pesach.dialog``),
so review.json and the review packs name the same text as before it was packed.
"""
import json
import os
from functools import lru_cache
from os.path import isdir, join

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALE = join(ROOT, "locale")
PACK = "teacher.json"


def langs() -> list:
    return sorted(d for d in os.listdir(LOCALE) if isdir(join(LOCALE, d)))


@lru_cache(maxsize=None)
def _read(path: str, stamp: int):
    """A file's text, read once for as long as it is unchanged (None if it isn't there)."""
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def _text(path: str):
    try:
        stamp = os.stat(path).st_mtime_ns
    except FileNotFoundError:
        return None
    return _read(path, stamp)


@lru_cache(maxsize=None)
def _parse(text: str) -> dict:
    return json.loads(text)


def _pack(lang: str) -> dict:
    text = _text(join(LOCALE, lang, PACK))
    return _parse(text) if text else {}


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
    text = _text(join(LOCALE, lang, name))
    if text is None:
        return []
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
