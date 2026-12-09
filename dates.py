"""When the festivals are: worked out on the device, for any year.

Every calendar is computed, never looked up, so nothing needs the internet:

* **Christian**: Christmas on 25 December; Easter by the Gregorian rule
  (the first Sunday after the first full moon after the spring equinox),
  and the Orthodox Easter by the Julian rule.
* **Jewish**: the Hebrew calendar is fixed arithmetic, so the dates are
  exact. Festivals begin at sunset the evening before.
* **Islamic**: the months begin when the new crescent moon is seen, so no
  table can know the day for sure. We use the tabular Islamic calendar and
  always say the date is approximate – a day either way.
* **Hindu and Buddhist**: lunisolar; we find the full or new moon
  (Meeus' algorithm) and say the date is approximate – communities and
  countries can celebrate a day apart.
* **Sikh**: Vaisakhi on 14 April (some keep the 13th), Bandi Chhor Divas
  with Diwali.
* **Bahá'í**: Naw-Rúz on the spring equinox (as in Tehran), Ridván 31 days
  later, and the fast the 19 days before Naw-Rúz.
* **Chinese**: the New Year at the new moon from 21 January to 20 February
  (Beijing time), Qingming when the sun has gone 15° past the equinox.
* **Shinto**: Shogatsu on 1 January, Shichi-go-san on 15 November.
* **Norse**: the blóts at the winter and summer solstice – kept on
  different days by different groups, so approximate.
* **Humanist** celebrations have no fixed date.

One more festival each (table.yaml's ``more_festivals``), for the calendar
and the answers: Shavuot (6 Sivan, 50 days after the first day of Pesach),
Pentecost (49 days after Easter, the Orthodox one after theirs), the Islamic
New Year (1 Muharram, approximate), Raksha Bandhan (the full moon after
Asalha's – Shravana's), Bodhi Day (8 December), World Humanist Day (21 June),
Guru Nanak's gurpurab (the full moon after Diwali – Kartik's), the Day of the
Covenant (26 November), Dongzhi (the winter solstice in Beijing), Setsubun
(usually 3 February) and the Winter Nights (around the first day of winter in
the old Icelandic calendar: the Saturday from 21 to 27 October).

Dates are ``datetime.date``; ``in_year(year)`` gives every festival in a
Gregorian year, ``in_month(year, month)`` those in a month.
"""
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

#: how sure a date is
EXACT, APPROX, NONE = "exact", "approx", "none"


@dataclass
class When:
    festival: str
    day: Optional[date]         # None: no fixed date
    sure: str                   # EXACT, APPROX or NONE
    method: str                 # "fixed", "computus", "hebrew", "islamic", "moon", "none"
    eve: bool = False           # begins at sunset the evening before
    other: Optional[date] = None   # Easter: the Orthodox one


# ---- Christian ------------------------------------------------------------------

def easter(year: int) -> date:
    """Western (Gregorian) Easter Sunday – the anonymous Gregorian algorithm."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return date(year, month, (h + l - 7 * m + 114) % 31 + 1)


def orthodox_easter(year: int) -> date:
    """Orthodox Easter: the Julian rule, given as a Gregorian date."""
    a, b, c = year % 4, year % 7, year % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    month = (d + e + 114) // 31
    julian = date(year, month, (d + e + 114) % 31 + 1)
    return julian + timedelta(days=year // 100 - year // 400 - 2)


# ---- Jewish (Reingold & Dershowitz, Calendrical Calculations) ---------------------

HEBREW_EPOCH = -1373427        # 1 Tishrei of year 1, as a proleptic Gregorian ordinal


def _elapsed(hy: int) -> int:
    months = (235 * hy - 234) // 19
    parts = 12084 + 13753 * months
    day = months * 29 + parts // 25920
    return day + 1 if (3 * (day + 1)) % 7 < 3 else day


def _delay(hy: int) -> int:
    ny0, ny1, ny2 = _elapsed(hy - 1), _elapsed(hy), _elapsed(hy + 1)
    if ny2 - ny1 == 356:
        return 2
    if ny1 - ny0 == 382:
        return 1
    return 0


def rosh_hashanah(hy: int) -> date:
    """1 Tishrei of Hebrew year ``hy``."""
    return date.fromordinal(HEBREW_EPOCH + _elapsed(hy) + _delay(hy))


def pesach(year: int) -> date:
    """15 Nisan in Gregorian ``year`` – always 163 days before the next 1 Tishrei."""
    return rosh_hashanah(year + 3761) - timedelta(days=163)


def hanukkah(year: int) -> date:
    """25 Kislev, the first day of Hanukkah, in Gregorian ``year`` (November or December)."""
    hy = year + 3761
    start = rosh_hashanah(hy)
    length = (rosh_hashanah(hy + 1) - start).days
    cheshvan = 30 if length % 10 == 5 else 29      # 355 or 385 days: a "complete" year
    return start + timedelta(days=30 + cheshvan + 24)


# ---- Islamic (the tabular calendar: approximate) -----------------------------------

def _islamic_ordinal(y: int, m: int, d: int) -> int:
    """The arithmetical Islamic calendar (epoch 16 July 622, Julian)."""
    return (d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 + (3 + 11 * y) // 30
            + 227014)


def islamic(year: int, month: int, day: int) -> List[date]:
    """Every Gregorian date in ``year`` that is (about) ``day`` of Islamic ``month``."""
    first = (year - 622) * 33 // 32
    out = []
    for iy in range(first - 1, first + 3):
        d = date.fromordinal(_islamic_ordinal(iy, month, day))
        if d.year == year:
            out.append(d)
    return out


# ---- the moon (Meeus, Astronomical Algorithms, chapter 49) --------------------------

def moon_phase(k: float) -> datetime:
    """The new moon (k whole) or full moon (k + 0.5) number k after January 2000, in UTC."""
    t = k / 1236.85
    jde = (2451550.09766 + 29.530588861 * k + 0.00015437 * t ** 2
           - 0.000000150 * t ** 3 + 0.00000000073 * t ** 4)
    e = 1 - 0.002516 * t - 0.0000074 * t ** 2
    rad = math.radians
    m = rad(2.5534 + 29.10535670 * k - 0.0000014 * t ** 2 - 0.00000011 * t ** 3)
    mp = rad(201.5643 + 385.81693528 * k + 0.0107582 * t ** 2 + 0.00001238 * t ** 3)
    f = rad(160.7108 + 390.67050284 * k - 0.0016118 * t ** 2 - 0.00000227 * t ** 3)
    om = rad(124.7746 - 1.56375588 * k + 0.0020672 * t ** 2 + 0.00000215 * t ** 3)
    if k % 1 == 0:          # new moon
        corr = (-0.40720 * math.sin(mp) + 0.17241 * e * math.sin(m) + 0.01608 * math.sin(2 * mp)
                + 0.01039 * math.sin(2 * f) + 0.00739 * e * math.sin(mp - m)
                - 0.00514 * e * math.sin(mp + m) + 0.00208 * e * e * math.sin(2 * m)
                - 0.00111 * math.sin(mp - 2 * f) - 0.00057 * math.sin(mp + 2 * f)
                + 0.00056 * e * math.sin(2 * mp + m) - 0.00042 * math.sin(3 * mp)
                + 0.00042 * e * math.sin(m + 2 * f) + 0.00038 * e * math.sin(m - 2 * f)
                - 0.00024 * e * math.sin(2 * mp - m) - 0.00017 * math.sin(om))
    else:                   # full moon
        corr = (-0.40614 * math.sin(mp) + 0.17302 * e * math.sin(m) + 0.01614 * math.sin(2 * mp)
                + 0.01043 * math.sin(2 * f) + 0.00734 * e * math.sin(mp - m)
                - 0.00515 * e * math.sin(mp + m) + 0.00209 * e * e * math.sin(2 * m)
                - 0.00111 * math.sin(mp - 2 * f) - 0.00057 * math.sin(mp + 2 * f)
                + 0.00056 * e * math.sin(2 * mp + m) - 0.00042 * math.sin(3 * mp)
                + 0.00042 * e * math.sin(m + 2 * f) + 0.00038 * e * math.sin(m - 2 * f)
                - 0.00024 * e * math.sin(2 * mp - m) - 0.00017 * math.sin(om))
    jde += corr
    return datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jde - 2451545.0)


#: the festivals' moon dates are given in India's time (Hindu festivals, and
#: Sri Lanka – where Vesak and Asalha Puja are kept by the moon – has the same)
SOUTH_ASIA = timezone(timedelta(hours=5, minutes=30))


# ---- the Hindu (and South Asian Buddhist) months ------------------------------------
#
# A lunar month runs from new moon to new moon and is named by the sign of the
# (sidereal) zodiac the sun enters during it: the month in which the sun enters
# Mesha is Chaitra, Vrishabha Vaishakha, and so on. A month in which the sun
# enters no sign is an extra (adhika) month, and the festivals are kept in the
# regular one after it – so "the month the sun enters Simha in" is always the
# right Shravana, also in a year with an extra month (2026, 2029 …).

#: the signs, from Mesha (0) – the month the sun enters each sign in
MESHA, VRISHABHA, KARKA, SIMHA, TULA, VRISCHIKA, MEENA = 0, 1, 3, 4, 6, 7, 11


def _jd(when: datetime) -> float:
    return 2451545.0 + (when - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400


def _sidereal_sun(when: datetime) -> float:
    """The sun's longitude in the sidereal zodiac (Lahiri ayanamsa), in degrees –
    Meeus chapter 25, low accuracy: good to a few minutes of time."""
    t = (_jd(when) - 2451545.0) / 36525
    rad = math.radians
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = rad(357.52911 + 35999.05029 * t - 0.0001537 * t * t)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m)
         + (0.019993 - 0.000101 * t) * math.sin(2 * m) + 0.000289 * math.sin(3 * m))
    apparent = l0 + c - 0.00569 - 0.00478 * math.sin(rad(125.04 - 1934.136 * t))
    ayanamsa = 23.85306 + 1.39694 * t
    return (apparent - ayanamsa) % 360


def sankranti(year: int, sign: int) -> datetime:
    """When the sun enters ``sign`` in ``year`` (Mesha around 14 April, then a month each)."""
    lo = datetime(year, 4, 14, tzinfo=timezone.utc) + timedelta(days=30.44 * sign - 6)
    if sign >= 9:                                   # Makara, Kumbha, Meena: early in the year
        lo -= timedelta(days=365.25)
    target = 30.0 * sign

    def past(when):
        return (_sidereal_sun(when) - target) % 360 < 180

    hi = lo + timedelta(days=12)
    while not past(hi):
        hi += timedelta(days=5)
    lo = hi - timedelta(days=5)
    while past(lo):
        lo -= timedelta(days=5)
    for _ in range(40):
        mid = lo + (hi - lo) / 2
        lo, hi = (lo, mid) if past(mid) else (mid, hi)
    return hi


def _new_moons_around(when: datetime):
    """The new moons just before and just after ``when``."""
    k = math.floor((_jd(when) - 2451550.09766) / 29.530588861)
    for i in (k - 1, k, k + 1):
        start, end = moon_phase(i), moon_phase(i + 1)
        if start <= when < end:
            return i, start, end
    raise ValueError(when)


def purnima(year: int, sign: int) -> date:
    """The full moon of the month the sun enters ``sign`` in – in South Asian time."""
    k, _, _ = _new_moons_around(sankranti(year, sign))
    return moon_phase(k + 0.5).astimezone(SOUTH_ASIA).date()


def amavasya_after(year: int, sign: int) -> date:
    """The new moon that ends the month the sun enters ``sign`` in – in South Asian time."""
    _, _, end = _new_moons_around(sankranti(year, sign))
    return end.astimezone(SOUTH_ASIA).date()


def holi(year: int) -> date:
    """The full moon of Phalguna – the month the sun enters Meena in."""
    return purnima(year, MEENA)


def vesak(year: int) -> date:
    """The full moon of Vaishakha – the month the sun enters Vrishabha in. Some
    countries (Thailand in 2026) keep it a month later after an extra month."""
    return purnima(year, VRISHABHA)


def asalha_puja(year: int) -> date:
    """The full moon of Ashadha – the month the sun enters Karka in."""
    return purnima(year, KARKA)


def diwali(year: int) -> date:
    """The new moon at the end of Ashvin – the month the sun enters Tula in."""
    return amavasya_after(year, TULA)


# ---- the sun: equinoxes and solstices (Meeus, chapter 27 – the mean values) --------

def _season(year: int, which: str) -> datetime:
    y = (year - 2000) / 1000
    jde = {"march": 2451623.80984 + 365242.37404 * y + 0.05169 * y ** 2 - 0.00411 * y ** 3 - 0.00057 * y ** 4,
           "june": 2451716.56767 + 365241.62603 * y + 0.00325 * y ** 2 + 0.00888 * y ** 3 - 0.00030 * y ** 4,
           "december": 2451900.05952 + 365242.74049 * y - 0.06223 * y ** 2 - 0.00823 * y ** 3
           + 0.00032 * y ** 4}[which]
    return datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jde - 2451545.0)


TEHRAN = timezone(timedelta(hours=3, minutes=30))
BEIJING = timezone(timedelta(hours=8))


def naw_ruz(year: int) -> date:
    """The day of the spring equinox in Tehran – the next day if it comes after sunset (about 18:15)."""
    eq = _season(year, "march").astimezone(TEHRAN)
    return eq.date() + timedelta(days=1 if (eq.hour, eq.minute) >= (18, 15) else 0)


def qingming(year: int) -> date:
    """The sun 15° past the spring equinox – about 15.2 days after it – in Beijing."""
    return (_season(year, "march") + timedelta(days=15.22)).astimezone(BEIJING).date()


def chinese_new_year(year: int) -> date:
    """The new moon from 21 January to 20 February, in Beijing time."""
    k0 = math.floor((year - 2000) * 12.3685) - 1
    for i in range(4):
        d = moon_phase(k0 + i).astimezone(BEIJING).date()
        if date(year, 1, 21) <= d <= date(year, 2, 20):
            return d
    raise ValueError(year)


def yom_kippur(year: int) -> date:
    """10 Tishrei: Rosh Hashanah + 9 days."""
    return rosh_hashanah(year + 3761) + timedelta(days=9)


def shavuot(year: int) -> date:
    """6 Sivan: the 50th day from the first day of Pesach (15 Nisan)."""
    return pesach(year) + timedelta(days=50)


def pentecost(year: int) -> date:
    """Whit Sunday: seven weeks after Easter Sunday."""
    return easter(year) + timedelta(days=49)


def raksha_bandhan(year: int) -> date:
    """The full moon of Shravana – the month the sun enters Simha in."""
    return purnima(year, SIMHA)


def gurpurab(year: int) -> date:
    """Guru Nanak's birthday, at the full moon of Kartik – the month the sun enters Vrischika in."""
    return purnima(year, VRISCHIKA)


def dongzhi(year: int) -> date:
    """The day of the winter solstice in Beijing."""
    return _season(year, "december").astimezone(BEIJING).date()


def winter_nights(year: int) -> date:
    """The first day of winter in the old Icelandic calendar: the Saturday from 21 to 27 October."""
    d = date(year, 10, 21)
    return d + timedelta(days=(5 - d.weekday()) % 7)


# ---- every festival in a year --------------------------------------------------------

def in_year(year: int) -> List[When]:
    out = [When("hanukkah", hanukkah(year), EXACT, "hebrew", eve=True),
           When("pesach", pesach(year), EXACT, "hebrew", eve=True),
           When("christmas", date(year, 12, 25), EXACT, "fixed"),
           When("easter", easter(year), EXACT, "computus", other=orthodox_easter(year)),
           When("diwali", diwali(year), APPROX, "moon"),
           When("holi", holi(year), APPROX, "moon"),
           When("vesak", vesak(year), APPROX, "moon"),
           When("asalha_puja", asalha_puja(year), APPROX, "moon"),
           When("naming_ceremony", None, NONE, "none"),
           When("humanist_confirmation", None, NONE, "none"),
           When("vaisakhi", date(year, 4, 14), APPROX, "vaisakhi"),
           When("bandi_chhor_divas", diwali(year), APPROX, "moon"),
           When("naw_ruz", naw_ruz(year), APPROX, "sun"),
           When("ridvan", naw_ruz(year) + timedelta(days=31), APPROX, "sun"),
           When("nineteen_day_fast", naw_ruz(year) - timedelta(days=19), APPROX, "sun"),
           When("chinese_new_year", chinese_new_year(year), APPROX, "moon"),
           When("qingming", qingming(year), APPROX, "sun"),
           When("shogatsu", date(year, 1, 1), EXACT, "fixed"),
           When("shichi_go_san", date(year, 11, 15), EXACT, "fixed"),
           When("midwinter_blot", _season(year, "december").date(), APPROX, "solstice"),
           When("midsummer_blot", _season(year, "june").date(), APPROX, "solstice"),
           When("yom_kippur", yom_kippur(year), EXACT, "hebrew", eve=True),
           When("lent", easter(year) - timedelta(days=46), EXACT, "lent"),
           When("shavuot", shavuot(year), EXACT, "hebrew", eve=True),
           When("pentecost", pentecost(year), EXACT, "pentecost", other=orthodox_easter(year) + timedelta(days=49)),
           When("raksha_bandhan", raksha_bandhan(year), APPROX, "moon"),
           When("bodhi_day", date(year, 12, 8), EXACT, "fixed"),
           When("world_humanist_day", date(year, 6, 21), EXACT, "fixed"),
           When("gurpurab", gurpurab(year), APPROX, "moon"),
           When("day_of_the_covenant", date(year, 11, 26), EXACT, "fixed"),
           When("dongzhi", dongzhi(year), APPROX, "winter_solstice"),
           When("setsubun", date(year, 2, 3), APPROX, "setsubun"),
           When("winter_nights", winter_nights(year), APPROX, "winter_nights")]
    for festival, month, day in (("ramadan", 9, 1), ("eid_al_fitr", 10, 1), ("eid_al_adha", 12, 10),
                                 ("islamic_new_year", 1, 1)):
        for d in islamic(year, month, day):
            out.append(When(festival, d, APPROX, "islamic"))
    return sorted(out, key=lambda w: (w.day is None, w.day or date.max))


def when(festival: str, year: int) -> List[When]:
    """The festival in ``year`` – usually one, an Islamic one can come twice."""
    return [w for w in in_year(year) if w.festival == festival]


def in_month(year: int, month: int) -> List[When]:
    return [w for w in in_year(year) if w.day and w.day.month == month]
