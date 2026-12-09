"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown and the boards
    python tools/make_guide.py --pdf      # and the PDF (needs weasyprint and markdown)

Every topic, its levels, a lesson as it goes with the boards as Emkay shows
them, the curriculum map, the comparison table, the calendar for this year
and the next, and the questions it answers are taken from the code, the
tables (table.yaml, world.yaml) and the English texts, so the guide says what
the teacher really does. The chapters told in words – the introduction, how
it teaches, review, privacy and languages – are the hand-written files in
docs/guide/ (00-…, 01-…, 20-…); this script leaves those alone and writes the
rest.

It needs the skill and ovos-teacher-core installed (pip install -e ".[test]").
"""
import argparse
import datetime
import os
import re
import shutil
import tempfile
from os.path import dirname, join

from ovos_teacher_core import curriculum as cur
from ovos_teacher_core.engine import BOTH, SCREEN, VOICE
from ovos_teacher_core.lesson import Lesson
from ovos_utils.fakebus import FakeBus

from ovos_skill_religion_teacher import ReligionTeacherSkill, dates, table
from ovos_skill_religion_teacher.engines import world

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
PICS = join(GUIDE, "boards")
LANG = "en-US"
FIT = {VOICE: "by voice alone", BOTH: "by voice, better with the screen", SCREEN: "needs the screen"}
LEVELS = [("Level 1 – festivals and stories (ages 6–9)",
           ["festivals", "symbols", "buildings", "stories", "same_or_different"]),
          ("Level 2 – what do people believe? (ages 10–13)",
           ["gods", "scriptures", "founders", "fasting", "coming_of_age"]),
          ("Level 3 – religion in the world (ages 14–18, draft)",
           ["timeline", "branches", "states", "freedom", "critique", "extremism"]),
          ("Level 4 – for grown-ups (draft)", ["phenomena", "methods", "dialogue"])]

ReligionTeacherSkill.lang = property(lambda self: LANG)
ReligionTeacherSkill.__del__ = lambda self: None
SKILL = ReligionTeacherSkill(bus=FakeBus(), skill_id="guide.religion")
SKILL.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
SKILL.initialize()
BY_ID = SKILL.engines
MAP = cur.load(join(ROOT, "curriculum"), list(BY_ID.values()))


def teacher(seed=3):
    import random
    t = SKILL._teacher()
    t.renderer.rng = random.Random(seed)
    return t


R = teacher().renderer


def line(key, data=None):
    try:
        return R.line(key, data or {})
    except KeyError:
        return None


def cap(text):
    return text[:1].upper() + text[1:] if text else text


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def board_svg(b, name):
    os.makedirs(PICS, exist_ok=True)
    with open(join(PICS, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(SKILL.draw_board(b))
    return f"boards/{name}.svg"


def lesson(eid, level):
    """A lesson as it goes – shown, done together, then alone, the second
    answer wrong on purpose – and up to three of its boards."""
    t = teacher()
    t.practice_count = 2
    learner = t.progress.add("Ida", BY_ID[eid].level(level).grade)
    session = Lesson(t, learner, eid, level=level, mode="lesson", count=2, seed=11)
    turn, asked, out, boards = session.start(), 0, [], []
    while True:
        for said, b in zip(turn.lines, turn.boards or [None] * len(turn.lines)):
            out.append(f"> **Emkay:** {said}  ")
            if b and b.get("drawing"):
                boards.append(b)
        if turn.done or not turn.expect:
            break
        p, asked = session.last_problem, asked + 1
        value = next(c for c in p.choices if c != p.answer) if asked == 2 else p.answer
        heard = R.say(value, "answer")
        out.append(f"> *Learner:* {heard}  ")
        turn = session.respond(heard)
    asking = [b for b in boards if b.get("solving") or b.get("step", -1) < 0]
    shown = [b for b in boards if b.get("step", -1) >= 0 and not b.get("solving")]
    picks = (asking[:1] + shown[-1:]) or boards[:1]
    return out, [board_svg(b, f"{eid}-{level}-{n}") for n, b in enumerate(picks)]


def doc_of(e):
    doc = type(e).__doc__ or ""
    return re.sub(r"\s+", " ", doc.strip()).replace("``", "`")


def topic_page(e, n):
    out = [f"## {n}. {cap(line('topic_' + e.id))}", ""]
    intro = line("intro_" + e.id)
    if intro:
        out += [f"*{intro}*", ""]
    doc = doc_of(e)
    if doc and "``id`` is the topic" not in doc:
        out += [doc, ""]
    out += [f"**{cap(FIT[e.voice_fit])}.**", "", "| Level | Grade | What is asked about |", "|---|---|---|"]
    for lvl in e.levels:
        items = []
        for v in lvl.params.values():
            for x in (v if isinstance(v, list) else [v]):
                said = R.say(x, "answer") if isinstance(x, str) else str(x)
                if x == "no":
                    said = line("name_no")
                items.append(said)
        out.append(f"| {lvl.id.replace('_', ' ')} | {line('grade_' + lvl.grade)} | {', '.join(items)} |")
    level = e.levels[-1].id
    said, pics = lesson(e.id, level)
    out += ["", "**A lesson, as it goes** (the learner's second answer is wrong on purpose):", "", *said, ""]
    if pics:
        out += ["**On the screen:**", "", " ".join(f"![]({p})" for p in pics), ""]
    return "\n".join(out)


def topics_page():
    out = ["# The topics", "", "Every topic is taught the same way – I show you, we do one together, you "
           "practise – and every answer is said side by side, also when it was right. The examples are in "
           "English; the Danish texts say the same.", ""]
    for title, eids in LEVELS:
        out += [f"| {title} | Works |", "|---|---|"]
        out += [f"| {line('topic_' + eid)} | {FIT[BY_ID[eid].voice_fit]} |" for eid in eids]
        out.append("")
    n = 0
    for title, eids in LEVELS:
        out += [f"# {title}", ""]
        for eid in eids:
            n += 1
            out += [topic_page(BY_ID[eid], n), ""]
    return "\n".join(out)


def map_page():
    out = ["# The curriculum map", "", "Our own reading of what a religion lesson can cover, grade by grade, on "
           "teacher-core's one ladder for all countries – side by side, and not a country's curriculum. It is "
           "not the Danish school subject *kristendomskundskab*, which has Christianity at its centre: here every "
           "religion and worldview is treated the same way. Level 4 is for grown-ups.", ""]
    for g, goals in MAP.goals.items():
        out += [f"## {cap(line('grade_' + g))}", ""]
        for goal in goals:
            games = ", ".join(f"{line('topic_' + ref.split('/')[0])} ({ref.split('/')[1].replace('_', ' ')})"
                              for ref in goal.practise)
            out.append(f"- {games}")
        out.append("")
    return "\n".join(out)


def name(i):
    return R.say(i, "answer") if i else "–"


def table_page():
    out = ["# The comparison table", "", "The heart of the teacher ([table.yaml](../../table.yaml)): every problem "
           "on levels 1 and 2 is made from it. Every religion and worldview has the same room. The order is the "
           "plan's order of listing – never a ranking.", "",
           "| | Building | Symbol | Festivals | Holy scriptures |", "|---|---|---|---|---|"]
    for r in table.RELIGIONS:
        fest = ", ".join(name(f) for f in table.FESTIVALS[r]) or "too many peoples to name two"
        out.append(f"| {cap(name(r))} | {name(table.BUILDING[r])} | {name(table.SYMBOL[r])} | {fest} | "
                   f"{name(table.SCRIPTURE[r])} |")
    out += ["", "## What people believe", "", "| | God, gods or none | Fasting | Growing up in the faith |",
            "|---|---|---|---|"]
    word = {"varies": "it varies", "none": "–"}
    for r in table.RELIGIONS + table.POSITIONS:
        god = word.get(table.GOD[r]) or name(table.GOD[r])
        fast = word.get(table.FAST.get(r)) or name(table.FAST.get(r)) if r in table.FAST else "–"
        rite = word.get(table.COMING_OF_AGE.get(r)) or name(table.COMING_OF_AGE.get(r)) \
            if r in table.COMING_OF_AGE else "–"
        out.append(f"| {cap(name(r))} | {god} | {fast} | {rite} |")
    out += ["", "## The same story in three religions", ""]
    for s in table.STORIES:
        out.append(f"- **{name(s)}** – {line('step_where_' + s)}")
    out += ["", "## Never offered as a wrong choice", "", "Some things belong to more than one tradition. Then "
            "the other tradition is never offered as the wrong answer:", ""]
    for item, rels in table.NOT_OFFERED.items():
        out.append(f"- {cap(name(item))}: never {', '.join(name(r) for r in rels)}")
    out += ["", "## Sources for levels 3 and 4", "", "From [world.yaml](../../world.yaml). The reviewers check "
            "them against the sources.", "", "| | Year | Source |", "|---|---|---|"]
    for e, v in world.EVENTS.items():
        out.append(f"| {cap(name(e))} | {v['year']} | {v['source']} |")
    out += ["", "| Country | State and religion | Source |", "|---|---|---|"]
    for cc, v in world.STATES.items():
        out.append(f"| {line('name_' + cc)} | {name(v['kind'])} | {v['source']} |")
    return "\n".join(out)


def calendar_page():
    this = datetime.date.today().year
    out = ["# The calendar", "", "Every date is worked out on the device, for any year – nothing is looked up. "
           "Approximate dates are always said as approximate. Here are this year and the next, as the teacher "
           "works them out:", ""]
    sure = {dates.EXACT: "exact", dates.APPROX: "approximate", dates.NONE: "no fixed date"}
    how = {"fixed": "fixed date", "computus": "the Easter rule", "hebrew": "the Hebrew calendar (begins the "
           "evening before)", "islamic": "the tabular Islamic calendar", "moon": "the new or full moon",
           "sun": "the spring equinox", "solstice": "the solstice", "vaisakhi": "14 April (or the 13th)",
           "lent": "46 days before Easter", "pentecost": "49 days after Easter",
           "winter_solstice": "the winter solstice", "setsubun": "usually 3 February",
           "winter_nights": "the Saturday from 21 to 27 October", "none": "–"}
    for y in (this, this + 1):
        out += [f"## {y}", "", "| Date | Festival or fast | Tradition | | How |", "|---|---|---|---|---|"]
        for w in dates.in_year(y):
            of = {**table.FESTIVAL_OF, **table.MORE_OF, **table.FAST_OF}.get(w.festival)
            day = w.day.strftime("%d %B").lstrip("0") if w.day else "–"
            out.append(f"| {day} | {cap(name(w.festival))} | {name(of)} | {sure[w.sure]} | {how[w.method]} |")
        out.append("")
    out += ["Asked \"when is Ramadan this year?\", the teacher answers, for example:", ""]
    for q in ("When is Ramadan this year?", "When is Hanukkah?", "When is Easter next year?",
              "Which festivals are there in April?"):
        a = SKILL.answer_question(q)
        if a:
            out.append(f"- \"{q}\" → \"{a['answer']}\"")
    return "\n".join(out)


def questions_page():
    asked = ["Which religion is the right one?", "Does God exist?", "Do you believe in God?",
             "What is Diwali?", "What is a gurdwara?", "Who was Noah?", "Who was Guru Nanak?",
             "What do Buddhists believe?", "What is Yom Kippur?",
             "What is the difference between Sunni and Shia?", "What is secularism?",
             "What is freedom of religion?"]
    out = ["# Questions it answers", "", "Asked of the assistant at any time – not only in a lesson – the religion "
           "teacher answers these through OpenVoiceOS' common query, before Wikipedia and the like, with the same "
           "lines the lessons say, and then offers to learn more. Parents can switch it off in the control panel "
           "(\"Answer questions\").", ""]
    for q in asked:
        a = SKILL.answer_question(q)
        if a:
            offer = f" – then: *{line(a['offer'], a.get('offer_data'))}*" if a.get("offer") else ""
            out.append(f"- \"{q}\" → \"{a['answer']}\"{offer}")
    return "\n".join(out) + "\n"


def index():
    hand = sorted(f for f in os.listdir(GUIDE) if re.match(r"(0\d|2\d)-.*\.md$", f))
    made = ["10-topics.md", "11-curriculum-map.md", "12-comparison-table.md", "13-calendar.md",
            "14-questions.md"]
    titles = {}
    for f in hand + made:
        with open(join(GUIDE, f), encoding="utf-8") as fh:
            titles[f] = fh.readline().lstrip("# ").strip()
    out = ["# Emkay's religion teacher – a guide for teachers and parents", "",
           "**[Download the whole guide as a PDF](emkay-religion-teacher-guide.pdf)** – or read it here:", ""]
    out += [f"{n}. [{titles[f]}]({f})" for n, f in enumerate(sorted(titles), 1)]
    out += ["", "Most of this guide is made from the teacher itself by "
            "[`tools/make_guide.py`](../../tools/make_guide.py), so it says what the teacher really does. "
            "The chapters told in words are the hand-written files here.", "",
            "**None of the texts are reviewed yet** – see [Review](20-review-privacy-languages.md)."]
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "Noto Sans", "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 16pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 5pt; vertical-align: top; text-align: left; word-break: break-word; }
th { background: #eef3f8; }
blockquote { margin: 4pt 0; padding: 1pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 1pt 0; }
img { width: 48%; margin: 2pt 0.5%; border-radius: 6px; }
blockquote, tr, img { page-break-inside: avoid; }
"""


def build_pdf():
    import markdown
    from weasyprint import HTML
    files = [join(GUIDE, f) for f in sorted(os.listdir(GUIDE)) if re.match(r"\d\d-.*\.md$", f)]
    text = "\n\n".join(open(f, encoding="utf-8").read() for f in files)
    html = markdown.markdown(text, extensions=["tables"])
    out = join(GUIDE, "emkay-religion-teacher-guide.pdf")
    HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>",
         base_url=GUIDE).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF")
    args = ap.parse_args()
    shutil.rmtree(PICS, ignore_errors=True)
    write(join(GUIDE, "10-topics.md"), topics_page())
    write(join(GUIDE, "11-curriculum-map.md"), map_page())
    write(join(GUIDE, "12-comparison-table.md"), table_page())
    write(join(GUIDE, "13-calendar.md"), calendar_page())
    write(join(GUIDE, "14-questions.md"), questions_page())
    write(join(GUIDE, "README.md"), index())
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf()
    SKILL.shutdown()
