# <img src='icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Religion Teacher

> **Alpha, not reviewed** – none of the texts have been read through by
> scholars of religion or by people from the religions and worldviews
> themselves yet. It is out as an alpha, marked as not reviewed here, in the
> control panel and in the Emkay store: children should try it together with a grown-up, and
> read [the guide](docs/guide/README.md) first. See [Review](#review).

Religions and worldviews, side by side, by voice – for everyone, from level 1. No religion
is put at the centre and none is ranked: it is a religion lesson where every
religion and worldview is treated the same way, and one is always compared
with the others – what is in common, and what is different? Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

So far, in 14 languages – written in Danish and English, and machine-translated into the other twelve (see [Languages](#languages)):

- the comparison table, with **Judaism, Christianity, Islam, Hinduism,
  Buddhism and humanism**, and since level 2 also **Sikhism, the Bahá'í
  Faith, the Chinese traditions (Taoism and Confucianism), Shinto, Norse
  religion (Ásatrú) and Indigenous religions** – and **atheism and
  agnosticism** where the question is about God
- **level 1, "festivals and stories"** (about 6–9 years), with the first six
- **level 2, "what do people believe?"** (about 10–13 years), with everyone
- **level 3, "religion in the world"** (about 14–18 years) – history,
  branches, state and religion, freedom of religion, criticism, and
  conflicts and extremism – as a **draft**: the plan puts it after the
  review, and these are the texts that need it most
- **level 4, for grown-ups** – myth, ritual and holy places compared, how
  scholars of religion work, and interreligious dialogue – also a draft
- **the calendar** – "when is Ramadan this year?"
- **where in the world** – a world map of where each group lives, from the
  Pew Research Center's figures for 2020 – "where do most Hindus live?"

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers: I show you, we do one together,
you practise.

[![Build](https://github.com/emkay-voice/ovos-skill-religion-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-religion-teacher/actions/workflows/publish.yml)

## Examples

- "Teach me about religions" – the first topic of your level not gone through yet
- "Teach me about festivals", "teach me about symbols", "teach me about buildings", "teach me about stories"
- "Teach me about in common or different"
- "Lær mig om religioner", "lær mig om fester", "lær mig om fælles eller forskelligt"
- "What is Diwali?", "what is a synagogue?", "who was Noah?" – asked of the whole assistant
- "When is Ramadan this year?", "when is Hanukkah?", "when is Easter next year?", "hvornår er diwali i 2027?"
- "Which festivals are there in December?", "hvilke højtider er der i næste måned?"
- "Show me the religions' calendar" – the year on the screen, every festival in its month
- "Which religion is the right one?" – see [The rules](#the-rules)
- "What do Buddhists believe?", "hvad er en gurdwara?", "hvem var Guru Nanak?", "when is Yom Kippur?"
- "Do you believe in God?" – the assistant has no faith of its own, and says so
- "Show me all the examples from the religion teacher" – every topic with one example
- "What have we gone through in religion?"
- "It's Sofie's turn"
- During a lesson: "hint", "say it again", "I don't know", "stop"

## A guide for teachers and parents

[docs/guide/](docs/guide) – what the teacher does, topic by topic with a
lesson as it goes and the screens, the curriculum map, the comparison table,
the calendar, the questions it answers, and its rules – also as a
[PDF](docs/guide/emkay-religion-teacher-guide.pdf). Most of it is made from
the teacher itself by `python tools/make_guide.py --pdf`.

## The comparison table

The heart of the teacher is [table.yaml](table.yaml): religion × property.
Every problem is made from it – nothing is written per problem.

| | Building | Symbol | Festivals | Holy scriptures |
|---|---|---|---|---|
| Judaism | synagogue | Star of David | Hanukkah, Pesach | Tanakh |
| Christianity | church | cross | Christmas, Easter | the Bible |
| Islam | mosque | crescent and star | Eid al-Fitr, Eid al-Adha | the Quran |
| Hinduism | mandir | Om | Diwali, Holi | the Vedas |
| Buddhism | Buddhist temple | dharma wheel | Vesak, Asalha Puja | the Tipitaka |
| Humanism | – | the happy human | naming ceremony, humanist confirmation | – |

And the same story in three religions: Noah (Nuh), Abraham (Ibrahim) and
Moses (Musa) – in Genesis and Exodus, in the Jewish Tanakh and the Christian
Bible, and in the Quran.

## Level 1: festivals and stories

| Topic | What is asked |
|---|---|
| Festivals | Where does Pesach belong? One from each religion and worldview first, then all twelve |
| Symbols | Whose sign is this? The symbol is drawn on the screen |
| Buildings | Who gathers here? And who has no holy building? |
| Stories | The story of Noah is told in Judaism and Christianity – where else? What is Abraham called in Islam? |
| In common or different | Judaism and Islam – and the story of Noah: in common or different? |

## Level 2: what do people believe?

Every religion and worldview in the table, and the same kinds of question:

| Topic | What is asked |
|---|---|
| God, gods or none | Many Sikhs – do they believe in one God, many gods or no god? Asked only where the answer is clear; for Hinduism, Buddhism, the Chinese traditions and Indigenous religions the answer is "it varies", and that is explained, never quizzed |
| Holy scriptures | Whose holy scripture is the Guru Granth Sahib? |
| Founders | Guru Nanak – which religion does he belong to? Names only: no pictures of founders or prophets, and the Prophet Muhammad's text says why |
| Fasting | Yom Kippur, Lent, Ramadan, the Bahá'í Fast, the uposatha days |
| Growing up in the faith | Bar and bat mitzvah, confirmation, Amrit Sanchar, Upanayana, Shinbyu, Seijin Shiki, humanist confirmation |
| Festivals, symbols, buildings | as on level 1, with every tradition |
| In common or different | now also what they believe about God, fasting and the golden rule – said in each tradition's own words, and where |

A wrong choice is never one that would also be right: Vaisakhi is also a
Hindu harvest festival, so Hinduism is never offered as the wrong answer for
it; Jesus is a prophet in Islam, so Islam is never the wrong answer for him
(table.yaml's `not_offered`). Indigenous religions are so many peoples that
no one festival or sign could stand for them all – the teacher says so
rather than pick one.

The three choices are drawn at random from the table, so no religion comes
first more often than another. Whatever the answer – right or wrong – the
teacher then says it side by side: what the festival is and how others do
it, or what is in common *and* what is different.

## The rules

From the plan, and held by the tests where a test can hold them:

- **Describing, never preaching.** "Christians believe that …", "in Islam
  …", "many Buddhists …" – never that something *is* true or false.
- **No favourite.** The same room, the same warmth and the same kind of
  example for every religion and worldview: two festivals each, one symbol,
  one building (or none), drawn the same size in the same style.
- **Always side by side** – what is in common and what is different.
- **"Many" and "some", never "all"** Muslims, Christians, Jews … A test
  checks every text.
- **No pictures of prophets or holy figures**, where a tradition avoids
  them, and no photos of people at all – only our own simple drawings of
  symbols and buildings.
- **Holy texts are referred to, not quoted** (book, chapter, sura). If a
  quotation is ever added, it will be from a translation without copyright,
  and say which one.
- **Never asks about your own faith, and keeps nothing about it.**
  Only which topics have been gone through is kept – never an answer, a
  score or a mistake. A test checks both.
- **"Which religion is the right one?"** – the teacher doesn't choose:
  people believe different things, and it is a good question to talk about
  with your family and others you trust. Then it offers to tell what
  religions and worldviews have in common, and what is different.

## Level 3: religion in the world (draft)

| Topic | What is asked |
|---|---|
| History | Which came first: the Reformation or the oldest Vedas? – said with their years, and only for events far enough apart to be sure |
| Branches | Sunni, Theravada, Reform Judaism – a branch of which religion? |
| State and religion | Denmark, Sweden, France, the USA, India, Germany, Iran …: a state church, a state religion, a secular state, or cooperation? |
| Freedom of religion | true or false – also the right to have no religion, and its limits |
| Criticism of and from religion | true or false – criticising ideas isn't attacking people; religions have both driven and opposed change |
| Conflicts and extremism | true or false – said calmly, with more than one view, and never so that a whole religion is blamed |

"What is the difference between Sunni and Shia?" and "… Catholics and
Protestants?" are answered in the pipeline too, as are "what is
secularism?" and "what is freedom of religion?".

## Level 4: for grown-ups (draft)

| Topic | What is asked |
|---|---|
| Myth, ritual and holy places | Ragnarök, salat, Bodh Gaya … – a myth, a ritual or a holy place? (A myth, in the study of religion, is a holy story – the word doesn't say it's untrue, and the teacher says so.) |
| How scholars of religion work | true or false – describing, not deciding who is right; source criticism; insider and outsider |
| Interreligious dialogue | true or false – understanding, not agreeing |

Every fact on these levels – the years, the constitutions – has its source in
[world.yaml](world.yaml), still to be checked by the reviewers.

## The calendar

Every date is worked out on the device, for any year – nothing is looked up
on the internet ([dates.py](dates.py)):

| | How | Said as |
|---|---|---|
| Christmas | 25 December (and the Orthodox 7 January) | exact |
| Easter | the first Sunday after the first full moon after the spring equinox, and the Orthodox Easter by the Julian rule | exact |
| Hanukkah, Pesach | the Hebrew calendar, which is fixed arithmetic | exact – beginning the evening before |
| Ramadan, Eid al-Fitr, Eid al-Adha | the tabular Islamic calendar | approximate: the months begin when the new moon is seen, so a day either way |
| Diwali, Holi, Vesak, Asalha Puja, Raksha Bandhan, Guru Nanak Gurpurab | the Hindu lunar month: new moon to new moon, named by the sidereal sign the sun enters in it (Lahiri), so a year with an extra month comes out right; the festival is that month's full moon, or for Diwali the new moon ending it (Meeus' algorithms, South Asian time) | approximate: places can celebrate a day apart |
| Yom Kippur | the Hebrew calendar | exact – beginning the evening before |
| Lent | Ash Wednesday, 46 days before Easter | exact |
| Pentecost, Shavuot | seven weeks after Easter (and the Orthodox Easter); seven weeks after Pesach | exact |
| The Islamic New Year | 1 Muharram, tabular | approximate |
| Vaisakhi | 14 April (some keep the 13th) | approximate |
| Bandi Chhor Divas | with Diwali | approximate |
| Naw-Rúz, Ridván, the Bahá'í Fast | the spring equinox as in Tehran; Ridván 31 days after, the Fast the 19 days before | approximate |
| Chinese New Year, Qingming, Dongzhi | the new moon from 21 January to 20 February; the sun 15° past the equinox; the December solstice in Beijing | approximate |
| Shogatsu, Shichi-go-san, Setsubun | 1 January, 15 November, usually 3 February | exact |
| The Norse blóts, the Winter Nights | the winter and summer solstice; the Saturday 21–27 October – each group chooses its day | approximate |
| Bodhi Day, the Day of the Covenant, World Humanist Day | 8 December, 26 November, 21 June | exact |
| Humanist naming ceremony and confirmation | – | no fixed date |

Every answer says how sure it is and how it is worked out, and approximate
dates are always said as approximate. The tests check the dates against the
published ones for recent years. After "when is …?" the teacher offers the
other festivals that month, side by side.

## Where in the world

"Where do most Hindus live?", "how many Muslims are there in the world?" or
"show me the world map of religions": the map shows the share of each group
in each of the six regions, and a level-3 topic asks the same. The figures are
the Pew Research Center's for 2020 ([world.yaml](world.yaml)), and the teacher
says so. The map is drawn from [Natural Earth](https://www.naturalearthdata.com)'s
countries (public domain), merged into Pew's regions by
[tools/worldmap.js](tools/worldmap.js). It shades one group at a time, the same
way for everyone, and in the overview names every group with 20 % or more in a
region.

## Questions to the assistant

"Hvad er diwali?", "hvad er en synagoge?", "hvem var Noa?", "what is Eid
al-Adha?" – asked of the whole assistant, the teacher answers through OVOS'
common query with the same lines the lessons say (so they are reviewed
once), side by side, then "shall we learn more?". Parents can switch the
answers off ("Answer questions").

## The screen

What is said is written on the screen as it is said (teacher-core's board).
Under it: the choices as tiles side by side, each with its symbol; the symbol
or building asked about; and for "in common or different?" two circles that
overlap, where the overlap lights up for "in common". A small line at the
bottom says the texts are not reviewed yet.

## Review

Every text is in [review.json](review.json). A text about a religion or
worldview counts as reviewed when a scholar of religion *and* someone from
each religion it is about have read it – a text comparing Hanukkah with
Diwali needs someone Jewish and someone Hindu. [tools/review.py](tools/review.py)
works out what each text is about and keeps the reviews already given.
A final release is blocked until every text in every language is reviewed –
the workflow's `reviewed` job. Until then it goes out only as alphas, marked
as not reviewed in the README, the control panel and the Emkay store. I'd like to ask a university's study of religion and the
religious communities and humanist organisations themselves to read them
through, so each can recognise itself.

For each religion and worldview there is a **review pack** in
[docs/review/](docs/review) – one page per language with every text about
it, and every sentence the templates make with it, and what I'd like the
reviewers to look at. `python tools/review_pack.py` writes them, and the
tests check they are up to date.

`python tools/transcript.py da-DK "fester" "Sofie" "1. klasse" "jødedom" …`
prints a whole lesson as it is said, for reading it through
(`--boards DIR` also writes the screens as pictures).

## When a child tells something serious

The lessons never ask about the child's own life. If a child tells something
serious anyway, teacher-core's shared safety layer takes over
([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)),
as in every teacher.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-religion-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, shorter lessons, and more time to think:

```json
{
  "practice_count": 4,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

Danish and English are written first. Swedish, Norwegian, German, French,
Dutch, Spanish, Italian, Portuguese (Portugal and Brazil), Catalan, Galician
and Basque are **machine-translated and not reviewed** – by a scholar of
religion nor by a native speaker – and are marked so in
[review.json](review.json), the control panel and the store. Corrections are
very welcome, also through OVOS Localize like every other skill. Examples that are
only true in Denmark (the Danish constitution, the 2017 blasphemy law) say
Denmark in every language. The `_vowel` versions of the date
and month lines are for a month that starts with a vowel; only Catalan needs them – "el 5
d'abril" but "el 5 de maig".

## Category
**Education**

## Tags
#education #teacher #family #religion #worldviews #calendar #religious-studies

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-religion-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
