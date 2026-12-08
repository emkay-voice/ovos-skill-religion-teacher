"""Print a lesson as it is said – for reading the texts through, and for
reviewers who would rather read than listen.

    python tools/transcript.py da-DK "fælles eller forskelligt" "Sofie" "otte år" "fælles" "forskelligt" …

The answers after the topic are what the child says, in order (name and age
first, as no learner is known yet). Nothing is kept: the learners file is a
temporary one. ``--boards DIR`` also writes the board as an SVG for every
line, so the pictures can be looked at too.
"""
import os
import sys
import tempfile
from os.path import join

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_religion_teacher import ReligionTeacherSkill


def transcript(lang, topic, answers, boards=None, seed=None):
    ReligionTeacherSkill.__del__ = lambda self: None
    ReligionTeacherSkill.lang = property(lambda self: lang)
    s = ReligionTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-religion-teacher.transcript")
    s.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
    s.initialize()
    out, queue, shown = [], list(answers), []

    def heard():
        said = queue.pop(0) if queue else None
        out.append(f"    > {said}" if said is not None else "    > (quiet)")
        return said

    def show(board):
        if board and boards:
            shown.append(board)
            with open(join(boards, f"{len(shown):03d}.svg"), "w", encoding="utf-8") as f:
                f.write(s.draw_board(board))

    s.say = lambda text, *a, **k: out.append(text)
    s.speak = s.say
    s.get_response = lambda dialog=None, *a, **k: (out.append(dialog), heard())[1]
    s.wait_for_answer = heard
    s.show_board = show
    s.gui = None
    if seed is not None:
        import random
        random.seed(seed)
    s.handle_lesson(Message("x", {"utterance": topic, "topic": topic}))
    s.shutdown()
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    boards = None
    if args[:1] == ["--boards"]:
        boards = args[1]
        os.makedirs(boards, exist_ok=True)
        args = args[2:]
    lang, topic, *answers = args
    print("\n".join(transcript(lang, topic, answers, boards)))
