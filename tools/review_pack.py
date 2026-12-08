"""Review packs: everything the Religion Teacher says about one religion or
worldview, in one language, on one page – for the people who review it.

    python tools/review_pack.py          # writes docs/review/<religion>.<lang>.md
    python tools/review_pack.py --check  # exit 1 if a pack is out of date (the tests do this)

A pack has two parts:

1. **The texts about it** – every dialog review.json says is about this
   religion, with all its variants, as it is in locale/.
2. **Sentences put together from templates** – "Forskelligt: I jødedommen er
   der yom kippur, og i islam ramadan." Templates are about no religion on
   their own, so they are reviewed here, as the sentences the children hear.

Nothing is made up for the pack: it is read from locale/ and from the
engines, so it changes when the texts change.
"""
import importlib.util
import os
import sys
from os.path import dirname, join

ROOT = dirname(dirname(__file__))
OUT = join(ROOT, "docs", "review")
LANGS = ["da-DK", "en-US"]
SEEDS = 60

INTRO = {
    "da-DK": """# Gennemsyn: {name}

Tak, fordi du vil læse med. Religionslæreren er en del af Emkay, en
stemmeassistent, der kører i browseren – den lærer børn om religioner og
livssyn side om side, uden at en af dem er i centrum. Her er alt, hvad den
siger om **{name}** på dansk.

Det, jeg gerne vil vide:

- Kan du genkende din tradition (eller dit fag) i teksterne? Er noget forkert,
  for forenklet eller sagt på en måde, I ikke selv ville sige det?
- Er det beskrivende og aldrig forkyndende – »mange kristne tror, at …«, aldrig
  at noget *er* sandt eller forkert?
- Står der »mange« og »nogle«, hvor der skal – aldrig »alle«?
- Er der noget, der kunne såre, eller som bør siges anderledes til børn?

Niveau 1 er for ca. 6–9 år, niveau 2 for ca. 10–13 år. Skriv gerne direkte i
et issue på GitHub, eller send mig en mail – og sig, om dit navn må stå i
review.json som den, der har læst det.

""",
    "en-US": """# Review: {name}

Thank you for reading along. The Religion Teacher is part of Emkay, a voice
assistant that runs in the browser – it teaches children about religions and
worldviews side by side, with none of them at the centre. Here is everything
it says about **{name}** in English.

What I'd like to know:

- Do you recognise your tradition (or your field) in the texts? Is anything
  wrong, too simplified, or put in a way you wouldn't put it yourselves?
- Is it describing and never preaching – "many Christians believe that …",
  never that something *is* true or false?
- Does it say "many" and "some" where it should – never "all"?
- Is there anything that could hurt, or that should be said differently to
  children?

Level 1 is for about 6–9 years, level 2 for about 10–13. Please write in an
issue on GitHub, or send me an email – and say whether your name may stand in
review.json as the one who has read it.

""",
}
HEADINGS = {
    "da-DK": ("## Teksterne om {name} ({n})", "## Sætninger sat sammen af skabeloner ({n})",
              "Hver tekst kan have flere udgaver – læreren vælger én hver gang. `{…}` fyldes ud, mens den taler."),
    "en-US": ("## The texts about {name} ({n})", "## Sentences put together from templates ({n})",
              "A text can have several versions – the teacher picks one each time. `{…}` is filled in as it speaks."),
}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, join(ROOT, "tools", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _lines(lang, name):
    with open(join(ROOT, "locale", lang, name), encoding="utf-8") as f:
        return [ln.rstrip("\n") for ln in f if ln.strip()]


def built(lang, religion, review, renderer, engines):
    from ovos_skill_religion_teacher import table
    name = renderer.line("name_" + religion)
    title = name[:1].upper() + name[1:]
    files = [n for n, st in sorted(review[lang].items())
             if religion in st["about"] and n.endswith((".dialog", ".voc", ".intent"))]
    head, templ, note = HEADINGS[lang]
    out = [INTRO[lang].format(name=title), head.format(name=name, n=len(files)), "", note, ""]
    for n in files:
        out.append(f"**{n}**")
        out.append("")
        out += [f"> {ln}  " for ln in _lines(lang, n)]
        out.append("")
    # sentences from templates that name this religion
    words = {renderer.line(k + religion).lower() for k in ("name_", "in_") if renderer.has(k + religion)}
    people = table.PEOPLE.get(religion)
    if people and renderer.has("people_" + people):
        words.add(renderer.line("people_" + people).lower())
    templated = review[lang]
    seen = []
    for e in engines:
        for lvl in e.levels:
            for seed in range(SEEDS):
                p = e.generate(lvl.id, seed)
                # the explanations – and a question only when this religion is its answer
                keys = [("step_" + s.key, s.data) for s in p.steps]
                if p.answer == religion:
                    keys.append(("q_" + p.question, p.data))
                for key, data in keys:
                    st = templated.get(key + ".dialog")
                    if not st or st["about"]:
                        continue            # a text about a religion is in part 1
                    for variant in renderer.variants(key):
                        line = renderer.fill(variant, data)
                        low = line.lower()
                        if any(w and w in low for w in words) and line not in seen:
                            seen.append(line)
    out += [templ.format(n=len(seen)), ""]
    out += [f"- {ln}" for ln in sorted(seen)]
    out.append("")
    return "\n".join(out)


class _Voice:
    """The skill's way of saying values, without starting a skill."""

    def __init__(self):
        import ovos_skill_religion_teacher as skill
        cls = skill.ReligionTeacherSkill
        self.locale_root = join(ROOT, "locale")
        self._words = cls._words.__get__(self)
        self.say_value = cls.say_value.__get__(self)


def packs() -> dict:
    """{path: text} for every religion and worldview and every language."""
    from ovos_skill_religion_teacher import table
    from ovos_skill_religion_teacher.engines import all_engines
    from ovos_teacher_core.speech import Renderer
    from ovos_teacher_core import curriculum

    review = _load("review").load()
    engines = all_engines()
    curriculum.load(join(ROOT, "curriculum"), engines)
    out = {}
    for lang in LANGS:
        r = Renderer(lang, [join(ROOT, "locale")], _Voice().say_value)
        for religion in table.RELIGIONS + table.POSITIONS:
            path = join(OUT, f"{religion}.{lang}.md")
            out[path] = built(lang, religion, review, r, engines)
    return out


if __name__ == "__main__":
    want = packs()
    if "--check" in sys.argv:
        stale = [p for p, text in want.items()
                 if not os.path.isfile(p) or open(p, encoding="utf-8").read() != text]
        sys.exit(f"review packs out of date: {len(stale)} – run python tools/review_pack.py" if stale else 0)
    os.makedirs(OUT, exist_ok=True)
    for path, text in want.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"{len(want)} packs in docs/review/")
