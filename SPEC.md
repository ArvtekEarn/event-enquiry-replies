# event-enquiry-replies — spec (Lab #30, GO 4 Dec 2026 ~16:10)

**What:** a free Agent Skill (Claude Code / Claude.ai / any SKILL.md-aware agent) for European wedding and event
vendors: venues, photographers, videographers, caterers, DJs, florists, planners. Paste a quote request; it checks
the date (real weekday, free/booked against the vendor's own calendar), guests, budget, missing facts and scam
patterns, computes the quote from their price list, and drafts the reply in the couple's language. The vendor
sends it themselves. Nothing is sent, nothing is hosted.

**For whom:** small vendors who answer enquiries by hand from their inbox, in FR/BE/NL/DE/IT/ES. Existing tools
are website chatbots (US/AU) or wedding CRMs (HoneyBook, Dubsado, 17hats: US-first, $20-80/month); none drafts an
in-inbox reply in the couple's language with a date check.

**Why it can matter to them:** one booking is €1-5k+ for a photographer, more for a venue; enquiries arrive
evenings and weekends; replies go out late. The facts line (date status + weekday + quote) is the part they
otherwise look up by hand.

## v0.1 (built 4 Dec 2026)
- `skill/event-enquiry-replies/SKILL.md`: workflow and reply rules (date free / booked / no date / weekday mismatch /
  over budget / follow-up), per language and register.
- `scripts/enquiry_check.py` (stdlib only, offline, deterministic):
  - language (fr/nl/de/en/it/es); event type (wedding, corporate, private party, christening);
  - dates in prose ("samedi 12 juin 2027", "13. Juni 2027", "June 19, 2027", "2 de octubre") and numeric
    (dd/mm/yyyy, ISO); real weekday vs the one written; year assumed when missing; past / short notice;
  - availability against `booked.txt` or an `.ics` export; peak flag (Fri/Sat May-Sep);
  - guests (prose and contact-form labels, ranges), budget (€ formats incl. "12k€", "9.500 €");
  - missing: date, guests, budget, location, timings;
  - scam patterns: overpayment/pay my planner, cheque, relay service / hearing-impaired, Western Union / gift
    cards / crypto, several cards; plus supporting hints (generic greeting, "the event", abroad);
  - quote: per guest × guests + fixed, minimum spend, deposit/balance, low/high for a guest range, budget gap.
- `profile.example.md`: prices, terms, dates file, tone.
- 21 tests (`tests/test_enquiry_check.py`), 7 sample enquiries checked by hand (FR/DE/NL/EN/IT/ES + contact forms).

## Out of v0.1
Reading the mailbox (Gmail add-on = v2 if the repo gets traction), sending, any hosted service, contracts,
VAT/tax advice (prices are used as the vendor writes them).

## Distribution (public repo needs his yes, as for malt-replies)
Public GitHub repo under ArvtekEarn, topics for the skill directories (skillsmp, claude-plugins.dev,
claudemarketplaces, claudepluginhub), `npx skills add ArvtekEarn/event-enquiry-replies`.
Posting in vendor groups would be in his name: not planned.

## Test and kill rule
6 weeks after public: < 30★ and no issue/feature request → archive. If it gets asks for a Gmail add-on, that's v2.

## Legal / exposure
MIT, as-is. No scraping, nothing sent, no personal data stored (the enquiry stays on the vendor's machine).
Not near his employer's field. No income in v0.1.
