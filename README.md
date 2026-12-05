# event-enquiry-replies

A free Agent Skill for wedding and event vendors in Europe (venues, photographers, videographers, caterers, DJs,
florists, planners). Paste a quote request, get:

- the facts: date with its real weekday, **free / booked** against your own calendar (text list or `.ics`),
  guests, budget, what's missing;
- a **scam check** for the classic vendor scams (overpayment, "pay my planner", cheque, relay service);
- the **quote maths** from your price list (per guest + fixed, minimum spend, deposit and balance);
- a reply draft in the couple's language (FR, NL, DE, EN, IT, ES) and register, ready to edit and send yourself.

Nothing is sent, nothing leaves your machine except what your AI assistant sees.

## Install
```
npx skills add ArvtekEarn/event-enquiry-replies
```
In Claude Code, as a plugin: `/plugin install event-enquiry-replies --marketplace ArvtekEarn/arvtek-skills`

Or copy `skill/event-enquiry-replies/` into `~/.claude/skills/`.

**Claude.ai (web, desktop app; Free plan too):** download [`event-enquiry-replies.zip`](https://github.com/ArvtekEarn/event-enquiry-replies/releases/latest/download/event-enquiry-replies.zip), then in Claude: Customize → Skills → **+** → Upload a skill. Code execution must be on (Settings → Capabilities). Paste your filled-in profile into the chat, or into a Project's instructions so it stays. On claude.ai, attach your calendar export (`.ics`) to the chat.

Copy `profile.example.md` to `vendor-profile.md` in your working folder and fill it in; export your calendar to
`booked.ics` or keep a `booked.txt` (one date per line).

## The checker alone
```
python3 skill/event-enquiry-replies/scripts/enquiry_check.py enquiry.txt --booked booked.txt \
        --per-guest 95 --fixed 2500 --min-spend 9000 --deposit 30
```
```
language: fr    event: wedding
date: Sat 2027-06-12: BOOKED (peak Fri/Sat), in 190 days
guests: 120
budget: 15,000 €
missing: nothing obvious
quote: 120 x 95 + 2500 = 13,900.00; total 13,900.00; deposit 30% = 4,170.00, balance 9,730.00
budget vs quote: +1,100.00
```

Python 3.9+, standard library only. Tests: `python3 -m unittest discover -s tests`.

MIT. Unofficial, as-is: check dates and prices before you send.
