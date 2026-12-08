# Review, privacy, languages and trying it

## Review

Every text is in `review.json`. A text about a religion or worldview counts as
reviewed when a scholar of religion *and* someone from each religion it is
about have read it – a text comparing Hanukkah with Diwali needs someone
Jewish and someone Hindu. Until every text in every language is reviewed,
the publish workflow refuses a release, so the teacher reaches neither PyPI
nor the Emkay store.

For each religion and worldview there is a **review pack** in `docs/review/`
– one page per language with every text about it and every sentence the
templates make with it. I'd like to ask a university's study of religion,
and the religious communities and humanist organisations themselves, to
read them through (issue #1 in the repository).

Levels 3 and 4 are drafts. They are the texts that need the review most:
history, the relation between state and religion in different countries,
criticism and extremism. Every fact there – the years, the constitutions –
has its source in `world.yaml`.

## Privacy

Everything happens on the device: the tables, the texts, the drawings and
the calendar. Nothing is sent anywhere. The teacher keeps only which topics
a learner has gone through.

## Languages

Danish and English first. The other Emkay languages come once the texts are
reviewed, through OVOS Localize like every other skill – a text about a
religion has to be right in every language, so they will be reviewed too.

## Trying it

On Emkay, or any OpenVoiceOS with ovos-teacher-core:

- "Teach me about religions" – the first topic of the child's level not gone through yet
- "Teach me about festivals", "… about in common or different", "… about God, gods or none"
- "When is Ramadan this year?", "Which festivals are there in December?"
- "Show me the religions' calendar"
- "Show me all the examples from the religion teacher" – every topic with one example

`python tools/transcript.py en-US "festivals" "Ida" "grade 1" …` prints a
whole lesson as it is said, and `--boards DIR` writes the screens as
pictures.
