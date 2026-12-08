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

**Claude.ai (web, desktop app; Free plan too):** download [`event-enquiry-replies.zip`](https://github.com/ArvtekEarn/event-enquiry-replies/releases/latest/download/event-enquiry-replies.zip), then in Claude: Customize → Skills → **+** → Upload a skill. Paste your filled-in profile into the chat, or into a Project's instructions so it stays. On claude.ai, attach your calendar export (`.ics`) to the chat.

Copy `profile.example.md` to `vendor-profile.md` in your working folder and fill it in; export your calendar to
`booked.ics` or keep a `booked.txt` (one date per line).

## About this version
This is the script-free edition (branch `directory`, made for Claude's plugin directory): Claude does the date,
weekday, availability and quote checks itself, following the steps in `SKILL.md`. The `main` branch has the same
skill plus an optional offline checker script and tests, for Claude Code users.

MIT. Unofficial, as-is: check dates and prices before you send.
