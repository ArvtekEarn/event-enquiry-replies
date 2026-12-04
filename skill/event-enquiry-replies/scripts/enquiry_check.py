#!/usr/bin/env python3
"""Offline checks on a wedding / event enquiry: language, date(s) and weekday, availability, guests, budget,
what's missing, scam patterns, and the quote maths.

Usage:
  enquiry_check.py enquiry.txt [--booked booked.txt|calendar.ics] [--per-guest 95 --fixed 0 --min-spend 6000
                   --deposit 30] [--today 2026-12-04] [--lang fr] [--json]
  cat enquiry.txt | enquiry_check.py - --booked booked.txt
booked.txt: one date per line (2027-06-12 or 12/06/2027), '#' comments allowed. An .ics file works too
(every all-day or timed event blocks its day). Stdlib only. Nothing leaves the machine.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata

STOPWORDS = {
    "fr": "le la les des une est pour nous vous avec dans sur pas que qui sont notre votre bonjour mariage invités salle".split(),
    "en": "the and for with you we our your are this that have would looking hello wedding guests venue".split(),
    "nl": "de het een en voor met wij jullie zijn niet ons onze hallo graag van trouw huwelijk gasten zaal ik".split(),
    "de": "der die das und für mit wir sie ist ein eine nicht unser unsere ihr hallo hochzeit gäste möchten".split(),
    "it": "il lo gli una per con che sono nostro nostra vostro ciao abbiamo matrimonio ospiti siamo della".split(),
    "es": "el los las un una para con por que nuestro nuestra hola somos boda invitados del queremos".split(),
}

MONTHS = {
    # fr
    "janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
    "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12,
    # en
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
    # nl
    "januari": 1, "februari": 2, "maart": 3, "mei": 5, "juni": 6, "juli": 7, "augustus": 8, "oktober": 10,
    # de
    "januar": 1, "februar": 2, "märz": 3, "maerz": 3, "dezember": 12,
    # it
    "gennaio": 1, "febbraio": 2, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7, "agosto": 8,
    "settembre": 9, "ottobre": 10, "dicembre": 12,
    # es
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
    "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}
WEEKDAYS = {  # Monday = 0
    "lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4, "samedi": 5, "dimanche": 6,
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6,
    "maandag": 0, "dinsdag": 1, "woensdag": 2, "donderdag": 3, "vrijdag": 4, "zaterdag": 5, "zondag": 6,
    "montag": 0, "dienstag": 1, "mittwoch": 2, "donnerstag": 3, "freitag": 4, "samstag": 5, "sonnabend": 5, "sonntag": 6,
    "lunedì": 0, "lunedi": 0, "martedì": 1, "martedi": 1, "mercoledì": 2, "mercoledi": 2, "giovedì": 3, "giovedi": 3,
    "venerdì": 4, "venerdi": 4, "sabato": 5, "domenica": 6,
    "lunes": 0, "martes": 1, "miércoles": 2, "miercoles": 2, "jueves": 3, "viernes": 4, "sábado": 5, "sabado": 5, "domingo": 6,
}
WD_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

_MONTH_RE = "|".join(sorted(MONTHS, key=len, reverse=True))
_WD_RE = "|".join(sorted(WEEKDAYS, key=len, reverse=True))
# "samedi 12 juin 2027", "12. Juni 2027", "12 de junio de 2027", "zaterdag 12 juni", "1er mai"
DAY_MONTH = re.compile(rf"(?:\b({_WD_RE})\b[,\s]+(?:den\s+|le\s+|il\s+|el\s+)?)?\b(\d{{1,2}})(?:er|e|st|nd|rd|th|\.)?\s+(?:de\s+)?({_MONTH_RE})\b(?:\s+(?:de\s+)?(\d{{4}}))?")
# "Saturday, June 12, 2027", "June 12th 2027"
MONTH_DAY = re.compile(rf"(?:\b({_WD_RE})\b[,\s]+)?\b({_MONTH_RE})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(\d{{4}}))?")
# 12/06/2027, 12.06.27, 12-06-2027 (day first: European), 2027-06-12 (ISO)
NUMERIC = re.compile(r"(?:\b(" + _WD_RE + r")\b[,\s]+)?\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b")
ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")

GUESTS = re.compile(
    r"(?:\b(?:environ|about|around|approx\.?|ca\.?|circa|ongeveer|ungefähr|etwa|circa|unos|alrededor de)\s+)?"
    r"\b(\d{1,4})(?:\s?(?:-|à|a|to|tot|bis|a)\s?(\d{1,4}))?\s*"
    r"(?:invités|invites|personnes|pers\.?|convives|guests|people|persons|pax|gasten|personen|mensen|"
    r"gäste|gaeste|ospiti|persone|invitados|personas|adultes|adults|volwassenen|erwachsene)\b")
GUESTS_LABEL = re.compile(
    r"(?:invités|invites|convives|personnes|guests|attendees|gasten|personen|gäste|gaeste|ospiti|invitados|pax)"
    r"(?:\s*\(?(?:approx\.?|environ|ca\.?|ongeveer)\)?)?\s*[:=]\s*(?:\D{0,12}?)(\d{1,4})(?:\s?(?:-|à|to|tot|bis|a)\s?(\d{1,4}))?")
MONEY = re.compile(r"(?:€\s?(\d[\d\s.,]*\d|\d)(\s?k)?|(\d[\d\s.,]*\d|\d)(\s?k)?\s?(?:€|eur\b|euros?\b))")

EVENT_TYPES = {
    "wedding": r"\bmariage|\bmari[ée]s?\b|\bmari(?:ons|er|ez|erons)\b|\bheirat|\bsposar|\bsposiamo\b|\bcasar(?:nos|emos)\b|\bnoces\b|\bwedding|\bhuwelijk|\btrouw|\bbruiloft|\bhochzeit|\bheirat|\bmatrimonio|\bnozze\b|\bsposi\b|\bboda\b|\bcasamos\b",
    "corporate": r"\bs[ée]minaire|\bentreprise\b|\bcorporate\b|\bcompany\b|\bteambuilding|\bteam[- ]building|\bbedrijf|\bpersoneelsfeest|\bfirmen|\bbetriebs|\baziendal|\bempresa\b|\bconf[ée]rence",
    "birthday / private party": r"\banniversaire|\bbirthday|\bverjaardag|\bgeburtstag|\bcompleanno|\bcumplea[ñn]os|\bf[êe]te\b|\bparty\b|\bfeest\b|\bfeier\b|\bfesta\b|\bfiesta\b",
    "christening / communion": r"\bbapt[êe]me|\bcommunion|\bchristening|\bdoop|\bcommunie|\btaufe|\bkommunion|\bbattesimo|\bbautizo|\bcomuni[óo]n",
}

GAPS = {
    "event date": None,  # computed
    "guest count": None,  # computed
    "budget": None,  # computed
    "location / venue": [r"\b[àa] (?:la |l')?[A-Z]", r"\blieu\b", r"\bsalle\b", r"\bch[âa]teau\b", r"\bdomaine\b",
                         r"\bvenue\b", r"\blocation\b", r"\bin [A-Z]", r"\bzaal\b", r"\blocatie\b", r"\bkasteel\b",
                         r"\bin (?:de |het )?[A-Z]", r"\bort\b", r"\blocation\b", r"\bschloss\b", r"\bin [A-ZÄÖÜ]",
                         r"\blocation\b", r"\bvilla\b", r"\ba [A-Z]", r"\blugar\b", r"\bfinca\b", r"\ben [A-Z]",
                         r"\bchez (?:vous|nous)\b", r"\bat your\b", r"\bbij jullie\b", r"\bbei ihnen\b", r"\bbei euch\b",
                         r"\bda voi\b", r"\ben vuestr"],
    "timings (hours)": [r"\b\d{1,2}\s?[h:]\s?\d{0,2}\b", r"\b\d{1,2}\s?(?:am|pm|uur|uhr)\b", r"\bc[ée]r[ée]monie\b",
                        r"\bceremony\b", r"\bceremonie\b", r"\btrauung\b", r"\bcerimonia\b", r"\bceremonia\b",
                        r"\bjourn[ée]e enti[èe]re\b", r"\bfull day\b", r"\bhele dag\b", r"\bganzt[äa]g", r"\btutto il giorno\b",
                        r"\bd[îi]ner\b", r"\bdinner\b", r"\bdiner\b", r"\babendessen\b", r"\bcena\b", r"\bsoir[ée]e\b",
                        r"\bevening\b", r"\bavond\b", r"\babend\b", r"\bsera\b", r"\bnoche\b"],
}

SCAM = {
    "overpayment / pay someone else for them (planner, coordinator, transport)": [
        r"\bmy (?:wedding )?(?:planner|coordinator|organi[sz]er)\b.*\b(?:pay|send|refund|balance|transfer)",
        r"\b(?:pay|send|refund|transfer)\b.*\b(?:my|the) (?:wedding |event )?(?:planner|coordinator|organi[sz]er|travel agent|transport|shipper)",
        r"\boverpa(?:y|id|yment)\b", r"\bextra (?:money|funds|amount)\b.*\b(?:send|forward|refund)",
        r"\bmon (?:organisateur|organisatrice|wedding planner)\b.*\b(?:payer|r[ée]gler|virer|rembourser)",
        r"\btrop[- ]per[çc]u\b", r"\bsurplus\b.*\b(?:rembourser|renvoyer|virer)",
        r"\bmijn (?:planner|weddingplanner)\b.*\b(?:betalen|overmaken|terugstorten)",
        r"\bmein(?:e|em)? (?:planer|planerin|hochzeitsplaner(?:in)?|organisator)\b.*\b(?:zahlen|überweisen|erstatten)"],
    "cheque / check payment": [r"\bch[eè]que\b", r"\bcheque\b", r"\bcashier'?s check\b", r"\bcertified check\b",
                               r"\bmoney order\b", r"\bscheck\b"],
    "can't call (hearing-impaired / relay service / abroad) and wants to pay by card or transfer right away": [
        r"\bhearing[- ]impaired\b", r"\bdeaf\b", r"\brelay (?:service|call)\b", r"\bcan'?t (?:talk|speak) on the phone\b",
        r"\bsourd(?:e)?\b", r"\bmalentendant", r"\bdoof\b", r"\bslechthorend", r"\bgehörlos", r"\bschwerhörig",
        r"\bsordo\b"],
    "money transfer service, gift cards or crypto": [r"\bwestern union\b", r"\bmoneygram\b", r"\bgift ?cards?\b",
                                                      r"\bcartes? cadeaux?\b", r"\bbitcoin\b", r"\bcrypto", r"\busdt\b",
                                                      r"\bwise transfer to\b"],
    "several cards / card details by email": [r"\b(?:several|multiple|two|three|different) (?:credit )?cards\b",
                                             r"\bcard (?:details|number)\b.*\b(?:email|mail|send)",
                                             r"\bplusieurs cartes\b", r"\bnum[ée]ro de carte\b"],
}
VAGUE_SCAM_HINTS = [r"\bdear (?:sir|madam|vendor|sir/madam)\b", r"\bthe event\b", r"\bmy (?:daughter|son)'?s wedding\b",
                    r"\bi am (?:currently )?(?:overseas|abroad|offshore|on an oil rig|in the military)\b",
                    r"\bi will be (?:relocating|moving) to\b"]

PEAK_MONTHS = {5, 6, 7, 8, 9}


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).lower()


def guess_language(text: str) -> str:
    words = re.findall(r"[a-zà-ÿß]+", _norm(text))
    scores = {lang: sum(w in set(sw) for w in words) for lang, sw in STOPWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "unknown"


def _year(y: str | None, month: int, day: int, today: dt.date) -> int:
    if y:
        yy = int(y)
        return yy + 2000 if yy < 100 else yy
    cand = dt.date(today.year, month, day) if _valid(today.year, month, day) else None
    return today.year if cand and cand >= today else today.year + 1


def _valid(y: int, m: int, d: int) -> bool:
    try:
        dt.date(y, m, d)
        return True
    except ValueError:
        return False


def find_dates(text: str, today: dt.date) -> list[dict]:
    """Every calendar date in the enquiry, with the weekday the client wrote (if any) and the real one."""
    t = _norm(text)
    found: dict[dt.date, dict] = {}
    spans: list[tuple[int, int]] = []

    def add(m: re.Match, wd: str | None, y: int, mo: int, d: int, year_given: bool):
        if any(a <= m.start() < b for a, b in spans) or not _valid(y, mo, d):
            return
        spans.append(m.span())
        date = dt.date(y, mo, d)
        written = WEEKDAYS.get(wd) if wd else None
        found.setdefault(date, {"date": date.isoformat(), "weekday": WD_EN[date.weekday()],
                                "year_assumed": not year_given,
                                "weekday_written": WD_EN[written] if written is not None else None,
                                "weekday_mismatch": written is not None and written != date.weekday()})

    for m in ISO.finditer(t):
        add(m, None, int(m[1]), int(m[2]), int(m[3]), True)
    for m in NUMERIC.finditer(t):
        d, mo = int(m[2]), int(m[3])
        if 1 <= mo <= 12:
            add(m, m[1], _year(m[4], mo, d, today), mo, d, True)
    for m in DAY_MONTH.finditer(t):
        mo, d = MONTHS[m[3]], int(m[2])
        add(m, m[1], _year(m[4], mo, d, today), mo, d, bool(m[4]))
    for m in MONTH_DAY.finditer(t):
        mo, d = MONTHS[m[2]], int(m[3])
        if m[2] in ("may", "mars", "mai") and not m[4] and not m[1]:
            continue  # "may 20 people" / "mars" too ambiguous without a year or weekday
        add(m, m[1], _year(m[4], mo, d, today), mo, d, bool(m[4]))
    return [found[k] for k in sorted(found)]


def find_guests(text: str) -> tuple[int, int] | None:
    t = _norm(text)
    best = None
    for m in [*GUESTS.finditer(t), *GUESTS_LABEL.finditer(t)]:
        lo = int(m[1])
        hi = int(m[2]) if m[2] else lo
        if 2 <= lo <= 2000 and hi >= lo:
            if best is None or hi > best[1]:
                best = (lo, hi)
    return best


def _amount(num: str, k: str | None) -> float | None:
    s = re.sub(r"\s", "", num)
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        s = re.sub(r"[.,]", "", s)
    else:
        s = s.replace(",", ".")
    try:
        v = float(s)
    except ValueError:
        return None
    return v * 1000 if k else v


def find_budget(text: str) -> float | None:
    t = _norm(text)
    vals = [v for m in MONEY.finditer(t)
            if (v := _amount(m[1] or m[3], m[2] or m[4])) is not None and v >= 50]
    return max(vals) if vals else None


def event_type(text: str) -> str | None:
    t = _norm(text)
    for name, pat in EVENT_TYPES.items():
        if re.search(pat, t):
            return name
    return None


def find_flags(text: str) -> list[str]:
    t = _norm(text)
    flags = [f"scam pattern: {label}" for label, pats in SCAM.items() if any(re.search(p, t) for p in pats)]
    if flags:
        hints = sum(bool(re.search(p, t)) for p in VAGUE_SCAM_HINTS)
        if hints:
            flags.append(f"scam pattern: {hints} more typical sign(s) (generic greeting, 'the event', abroad)")
    return flags


def load_booked(path: str) -> set[dt.date]:
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    out: set[dt.date] = set()
    if "BEGIN:VCALENDAR" in raw:
        for m in re.finditer(r"^DTSTART[^:\n]*:(\d{4})(\d{2})(\d{2})", raw, re.M):
            out.add(dt.date(int(m[1]), int(m[2]), int(m[3])))
        return out
    for line in raw.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if m := ISO.search(line):
            out.add(dt.date(int(m[1]), int(m[2]), int(m[3])))
        elif m := re.search(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b", line):
            out.add(dt.date(int(m[3]), int(m[2]), int(m[1])))
    return out


def quote(guests: int, per_guest: float = 0.0, fixed: float = 0.0, min_spend: float = 0.0,
          deposit_pct: float = 0.0) -> dict:
    if guests <= 0 or per_guest < 0 or fixed < 0 or min_spend < 0 or not 0 <= deposit_pct <= 100:
        raise ValueError("guests > 0; prices >= 0; deposit 0-100 %")
    base = round(per_guest * guests + fixed, 2)
    total = max(base, min_spend)
    return {"guests": guests, "per_guest": per_guest, "fixed": fixed, "subtotal": base,
            "minimum_spend": min_spend, "minimum_applies": min_spend > base, "total": round(total, 2),
            "deposit_pct": deposit_pct, "deposit": round(total * deposit_pct / 100, 2),
            "balance": round(total - total * deposit_pct / 100, 2)}


def analyse(text: str, today: dt.date | None = None, booked: set[dt.date] | None = None,
            per_guest: float = 0.0, fixed: float = 0.0, min_spend: float = 0.0, deposit_pct: float = 0.0,
            lang: str | None = None) -> dict:
    today = today or dt.date.today()
    flags = find_flags(text)
    dates = find_dates(text, today)
    for d in dates:
        day = dt.date.fromisoformat(d["date"])
        d["lead_days"] = (day - today).days
        d["peak"] = day.month in PEAK_MONTHS and day.weekday() in (4, 5)
        d["status"] = ("past" if day < today else "unknown (no calendar given)" if booked is None
                       else "BOOKED" if day in booked else "free")
    guests = find_guests(text)
    budget = find_budget(text)
    missing = []
    if not dates:
        missing.append("event date")
    if not guests:
        missing.append("guest count")
    if budget is None:
        missing.append("budget")
    t = text  # keep case for proper-noun place hints
    for name in ("location / venue", "timings (hours)"):
        if not any(re.search(p, t) or re.search(p, _norm(t)) for p in GAPS[name]):
            missing.append(name)
    out = {"language": lang or guess_language(text), "event_type": event_type(text), "dates": dates,
           "guests": list(guests) if guests else None, "budget": budget,
           "missing": [] if flags else missing, "flags": flags}
    for d in dates:
        if d["weekday_mismatch"]:
            out.setdefault("notes", []).append(
                f"{d['date']} is a {d['weekday']}, the enquiry says {d['weekday_written']}: ask which one")
        if d["year_assumed"]:
            out.setdefault("notes", []).append(f"{d['date']}: no year written, assumed the next one")
        if 0 <= d["lead_days"] < 60:
            out.setdefault("notes", []).append(f"{d['date']}: short notice ({d['lead_days']} days)")
    if guests and (per_guest or fixed or min_spend):
        q = quote(guests[1], per_guest, fixed, min_spend, deposit_pct)
        if guests[0] != guests[1]:
            q["low_guests_total"] = quote(guests[0], per_guest, fixed, min_spend, deposit_pct)["total"]
        out["quote"] = q
    if budget and "quote" in out:
        out["budget_vs_quote"] = round(budget - out["quote"]["total"], 2)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", help="text file with the enquiry, or - for stdin")
    ap.add_argument("--booked", help="your booked dates: text file (one date per line) or .ics export")
    ap.add_argument("--per-guest", type=float, default=0.0, help="price per guest (as in your price list)")
    ap.add_argument("--fixed", type=float, default=0.0, help="fixed part (venue hire, photo package, travel…)")
    ap.add_argument("--min-spend", type=float, default=0.0, help="minimum spend for the date, if any")
    ap.add_argument("--deposit", type=float, default=0.0, help="deposit %% to confirm the date")
    ap.add_argument("--today", help="YYYY-MM-DD (default: today)")
    ap.add_argument("--lang", help="force the language (fr, nl, de, en, it, es)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.file == "-":
        text = sys.stdin.read()
    else:
        with open(a.file, encoding="utf-8") as fh:
            text = fh.read()
    today = dt.date.fromisoformat(a.today) if a.today else None
    booked = load_booked(a.booked) if a.booked else None
    res = analyse(text, today, booked, a.per_guest, a.fixed, a.min_spend, a.deposit, a.lang)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    print(f"language: {res['language']}    event: {res['event_type'] or 'not stated'}")
    for f in res["flags"]:
        print(f"WARNING {f}")
    for d in res["dates"]:
        extra = " (peak Fri/Sat)" if d["peak"] else ""
        print(f"date: {d['weekday']} {d['date']}: {d['status']}{extra}, in {d['lead_days']} days")
    if not res["dates"]:
        print("date: none found")
    g = res["guests"]
    print("guests: " + (f"{g[0]}" if g and g[0] == g[1] else f"{g[0]}-{g[1]}" if g else "not stated"))
    print("budget: " + (f"{res['budget']:,.0f} €" if res["budget"] is not None else "not stated"))
    if res["flags"]:
        print("missing: (skipped: handle the warnings first)")
    else:
        print("missing: " + (", ".join(res["missing"]) or "nothing obvious"))
    for n in res.get("notes", []):
        print(f"note: {n}")
    if "quote" in res:
        q = res["quote"]
        line = f"quote: {q['guests']} x {q['per_guest']:g} + {q['fixed']:g} = {q['subtotal']:,.2f}"
        if q["minimum_applies"]:
            line += f" -> minimum spend {q['minimum_spend']:,.2f}"
        line += f"; total {q['total']:,.2f}"
        if q["deposit_pct"]:
            line += f"; deposit {q['deposit_pct']:g}% = {q['deposit']:,.2f}, balance {q['balance']:,.2f}"
        print(line)
        if "low_guests_total" in q:
            print(f"quote at {g[0]} guests: {q['low_guests_total']:,.2f}")
        if "budget_vs_quote" in res:
            diff = res["budget_vs_quote"]
            print(f"budget vs quote: {'+' if diff >= 0 else ''}{diff:,.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
