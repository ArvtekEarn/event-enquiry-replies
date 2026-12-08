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

## 2. Do the checks yourself
Work through the enquiry and write down each result before drafting. If you have a code tool (code execution,
a shell), use it for the weekday and the sums; otherwise compute carefully and re-check.

- **Language**: the one the couple wrote in (FR, NL, DE, EN, IT, ES); answer in it.
- **Event type**: wedding, corporate (séminaire, bedrijf, Firmen…), birthday / private party, christening /
  communion, or not stated.
- **Every date** in the text, in any form ("samedi 12 juin 2027", "12. Juni", "June 12th", "12/06/2027" read
  day-first as in Europe, "2027-06-12"). For each one:
  - the **real weekday** of that date. Compute it, never copy the one written. Anchors: 1 Jan 2026 = Thursday,
    1 Jan 2027 = Friday, 1 Jan 2028 = Saturday (2028 is a leap year), 1 Jan 2029 = Monday;
  - **weekday mismatch** if the couple wrote a weekday that isn't the real one: note it, ask which date they mean;
  - **year assumed** if none is written: take the next occurrence from today, and say so;
  - **status**: `past` if before today; `BOOKED` if it is in the vendor's booked dates; `free` if a booked-dates
    list or calendar was given and it isn't in it; `unknown` if no calendar was given (then never say it is free).
    A `booked.txt` has one date per line (`2027-06-12` or `12/06/2027`, `#` starts a comment); in an `.ics` file
    every event blocks the day of its `DTSTART` line (`DTSTART;VALUE=DATE:20270612` → 12 June 2027);
  - **lead time** in days from today; under 60 days → note "short notice";
  - **peak**: a Friday or Saturday from May to September.
- **Guests**: the number or range ("about 120 guests", "80-100 personnes", "gasten: 90"). For a range, quote on
  the top number and give the total for the low one too.
- **Budget**: the largest amount in € they mention ("15k", "15.000 €", "€15,000").
- **Missing**: which of these the enquiry doesn't give: event date, guest count, budget, location / venue,
  timings (hours, ceremony, dinner, evening). Skip this list if there is a scam warning.
- **Quote maths** (only with prices from the profile that fit this event: season, weekday, package):
  subtotal = price per guest × guests + fixed part; total = the higher of subtotal and the minimum spend for that
  date (say when the minimum applies); deposit = total × deposit %; balance = total − deposit;
  budget vs quote = budget − total. Round to cents and show the sum in one line, e.g.
  `120 × 95 + 2,500 = 13,900.00; deposit 30 % = 4,170.00, balance 9,730.00; budget +1,100.00`.
- **Scam signs** (step 3): cheque / cashier's check / money order; overpayment or "send the extra / the balance to
  my planner, coordinator, transport, travel agent"; can't talk on the phone (hearing-impaired, relay service,
  abroad, on an oil rig, in the military) with an urgent card or transfer payment; Western Union, MoneyGram, gift
  cards, crypto; several cards or card numbers by email. Generic greeting ("Dear Sir/Madam"), "the event" with no
  detail, "my daughter's wedding" from abroad make it more likely.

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
