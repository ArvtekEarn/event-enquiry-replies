---
name: event-enquiry-replies
description: Draft fast, accurate replies to wedding and event enquiries for venues, photographers, videographers, caterers, DJs, florists and planners in Europe. Use when the user pastes a quote request or contact-form email ("is the date free?", "what are your prices?", "demande de devis mariage", "offerte huwelijk", "Anfrage Hochzeit"). Checks the date against the vendor's booked dates (text list or .ics), the weekday, guests and budget, computes the quote from their price list, flags the known wedding-vendor scams, and writes the reply in the couple's language (FR, NL, DE, EN, IT, ES).
---

# Event enquiry replies

The vendor pastes an enquiry. You produce a reply they edit and send **themselves** from their own mailbox.
You never send anything, never invent a price, a package or a free date.

## 1. Load the vendor's facts
Look for `vendor-profile.md` in the working directory (template: `profile.example.md` next to this file) and a
booked-dates file (`booked.txt`, one date per line, or an `.ics` export of their calendar).
If missing, ask only for what this reply needs: business name, their prices for this kind of event, whether the
date is free, first name for the signature. Never guess availability: without a calendar, the reply says
"let me confirm the date" or asks the vendor first.

## 2. Run the checks
Save the enquiry to a temp file and run:

```
python3 scripts/enquiry_check.py enquiry.txt --booked booked.txt --per-guest <price> --fixed <fixed part> \
        --min-spend <minimum for that date> --deposit <%>
```

Use the prices from the profile that fit this event (season, weekday, package). Leave out what doesn't apply.
It prints language, event type, each date with its real weekday and status (free / BOOKED / past), guests, budget,
what's missing, notes (weekday mismatch, year assumed, short notice) and the quote maths.
If there's no shell, do the same checks by reading the text and a calendar the user gives you.

## 3. Handle warnings first
**Scam pattern** (cheque, overpayment, "send the balance to my planner/coordinator/transport", relay service or
"can't talk on the phone" plus urgent payment, Western Union, gift cards, crypto, several cards): this is the
classic wedding-vendor overpayment scam. Tell the user plainly, suggest not replying, or a one-line reply that
payments only go by bank transfer from the client to the vendor, under their own terms, after a call. Draft nothing else unless asked.

## 4. Pick the reply type
- **Date free**: thank them, confirm the date is free *as of today* (not held), the package that fits with its price,
  what the price includes, the 2-3 missing facts as questions, the next step (visit / call / tasting / option on the
  date for N days, as in the profile), and how to confirm (deposit % if the profile has one).
- **Date booked**: say so in the first line, then offer what the profile allows: nearby free dates (check the file:
  the Friday/Sunday of the same weekend, the same Saturday a week before/after), a colleague's name if the profile
  lists one, or a waiting list. Short and warm.
- **No date yet**: give the price range for their season and guest count, ask for 2-3 candidate dates, and say
  which Saturdays in their season are still free if they ask.
- **Weekday mismatch**: never pick one; ask which date they mean, and quote for both if they differ in price.
- **Over budget**: a lighter option (fewer hours, weekday, off-season, smaller package) from the profile, never a
  discount the vendor didn't set.

## 5. Write it
Language: the couple's (from the check). Register: their form of address (`tu`/`vous`, `je`/`u`, `du`/`Sie`);
if unsure, formal. Length 100-180 words, one price block at most. Use their first names if signed.
Structure: first line answers the question they asked (date / price), then details, then one clear next step.
No clichés ("félicitations pour vos fiançailles !" once is fine, not a paragraph), no exclamation-mark chains,
no emoji unless the couple used them, no pressure ("only 1 date left!") unless true from the file.

## 6. Follow-up
No answer after 4-6 days: 2-3 lines, one new useful element (a free visit slot, the option date ending), no guilt.
One follow-up only unless the user asks.

## Output
1. Warnings (if any), one line each.
2. The facts line: date + weekday + status, guests, budget vs quote.
3. The reply, in a code block so it can be copied whole.
4. What the vendor should check before sending: the date status (their calendar may be newer than the file),
   prices and what's included, any option/deposit terms quoted, anything you assumed (year, guest number).
