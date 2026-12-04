import datetime as dt
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT_DIR = os.path.join(HERE, "..", "skill", "event-enquiry-replies", "scripts")
sys.path.insert(0, SCRIPT_DIR)
import enquiry_check as ec  # noqa: E402

TODAY = dt.date(2026, 12, 4)
FR = ("Bonjour, nous nous marions le samedi 12 juin 2027 et cherchons une salle pour environ 120 invités, "
      "cérémonie laïque à 15h puis dîner. Notre budget est de 15 000 €. Merci, Julie et Marc")
DE = ("Hallo, wir möchten am Samstag, 13. Juni 2027 heiraten und suchen einen Fotografen für die Trauung um "
      "14 Uhr in Schloss Burg. Ca. 80-100 Gäste.")
NL = "Dag, wij trouwen op zaterdag 4 september 2027 en zoeken een zaal voor 150 gasten. Groetjes, Lotte"
EN_SCAM = ("Dear Sir/Madam, I am hearing impaired so I use a relay service. I want to book you for my daughter's "
           "wedding on June 19, 2027. I will pay with a certified check and you will send the balance to my "
           "wedding planner.")
EN_NODATE = "Hi! We're looking at your venue for our wedding next summer, around 90 guests. Can you send your packages?"
IT = "Ciao, ci sposiamo sabato 18 settembre 2027 a Firenze, circa 60 ospiti, budget 8.000 euro."
ES = "Hola, nos casamos el 2 de octubre de 2027, somos unos 70 invitados."


class Language(unittest.TestCase):
    def test_languages(self):
        for text, lang in [(FR, "fr"), (DE, "de"), (NL, "nl"), (EN_SCAM, "en"), (IT, "it"), (ES, "es")]:
            self.assertEqual(ec.guess_language(text), lang, text)

    def test_event_type(self):
        for text in (FR, DE, NL, EN_SCAM, IT, ES):
            self.assertEqual(ec.event_type(text), "wedding", text)
        self.assertEqual(ec.event_type("Séminaire d'entreprise pour 40 personnes"), "corporate")


class Dates(unittest.TestCase):
    def test_written_dates(self):
        cases = [(FR, "2027-06-12"), (DE, "2027-06-13"), (NL, "2027-09-04"), (EN_SCAM, "2027-06-19"),
                 (IT, "2027-09-18"), (ES, "2027-10-02"), ("le 12/06/2027", "2027-06-12"),
                 ("am 12.06.27", "2027-06-12"), ("on 2027-06-12", "2027-06-12")]
        for text, iso in cases:
            self.assertEqual([d["date"] for d in ec.find_dates(text, TODAY)], [iso], text)

    def test_weekday_mismatch(self):
        d = ec.find_dates(DE, TODAY)[0]  # 13 June 2027 is a Sunday
        self.assertTrue(d["weekday_mismatch"])
        self.assertFalse(ec.find_dates(FR, TODAY)[0]["weekday_mismatch"])

    def test_year_assumed(self):
        d = ec.find_dates("le samedi 12 juin", TODAY)[0]
        self.assertEqual(d["date"], "2027-06-12")
        self.assertTrue(d["year_assumed"])

    def test_may_ambiguity(self):
        self.assertEqual(ec.find_dates("we may 20 people", TODAY), [])

    def test_two_dates(self):
        got = [d["date"] for d in ec.find_dates("le 12 juin 2027 ou le 19 juin 2027", TODAY)]
        self.assertEqual(got, ["2027-06-12", "2027-06-19"])


class Facts(unittest.TestCase):
    def test_guests(self):
        self.assertEqual(ec.find_guests(FR), (120, 120))
        self.assertEqual(ec.find_guests(DE), (80, 100))
        self.assertEqual(ec.find_guests(NL), (150, 150))
        self.assertIsNone(ec.find_guests("Bonjour"))

    def test_contact_form_labels(self):
        self.assertEqual(ec.find_guests("Nombre d'invités : 110\nType : Mariage"), (110, 110))
        self.assertEqual(ec.find_guests("Aantal gasten: 85"), (85, 85))
        self.assertEqual(ec.find_guests("Anzahl Gäste: ca. 60-70"), (60, 70))
        self.assertEqual(ec.find_guests("Guests: around 120"), (120, 120))

    def test_budget(self):
        self.assertEqual(ec.find_budget(FR), 15000)
        self.assertEqual(ec.find_budget(IT), 8000)
        self.assertEqual(ec.find_budget("budget 12k€"), 12000)
        self.assertEqual(ec.find_budget("€ 9.500"), 9500)
        self.assertIsNone(ec.find_budget(NL))

    def test_missing(self):
        r = ec.analyse(EN_NODATE, TODAY)
        self.assertIn("event date", r["missing"])
        self.assertIn("budget", r["missing"])
        self.assertNotIn("guest count", r["missing"])


class Scam(unittest.TestCase):
    def test_overpayment_scam(self):
        flags = ec.find_flags(EN_SCAM)
        self.assertTrue(any("overpayment" in f for f in flags))
        self.assertTrue(any("cheque" in f for f in flags))
        self.assertEqual(ec.analyse(EN_SCAM, TODAY)["missing"], [])

    def test_clean_enquiries_not_flagged(self):
        for text in (FR, DE, NL, EN_NODATE, IT, ES):
            self.assertEqual(ec.find_flags(text), [], text)


class Availability(unittest.TestCase):
    def test_booked_and_free(self):
        r = ec.analyse("le 12 juin 2027 ou le 19 juin 2027", TODAY, {dt.date(2027, 6, 12)})
        self.assertEqual([d["status"] for d in r["dates"]], ["BOOKED", "free"])

    def test_past_and_unknown(self):
        r = ec.analyse("le 12 juin 2026 ou le 19 juin 2027", TODAY)
        self.assertEqual([d["status"] for d in r["dates"]], ["past", "unknown (no calendar given)"])

    def test_load_text_and_ics(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "b.txt")
            open(p, "w").write("# x\n2027-06-12\n19/06/2027 # mariage\n")
            self.assertEqual(ec.load_booked(p), {dt.date(2027, 6, 12), dt.date(2027, 6, 19)})
            q = os.path.join(d, "c.ics")
            open(q, "w").write("BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:20270612\nEND:VEVENT\n"
                               "BEGIN:VEVENT\nDTSTART:20270703T140000Z\nEND:VEVENT\nEND:VCALENDAR\n")
            self.assertEqual(ec.load_booked(q), {dt.date(2027, 6, 12), dt.date(2027, 7, 3)})


class Quote(unittest.TestCase):
    def test_maths(self):
        q = ec.quote(120, per_guest=95, fixed=2500, min_spend=9000, deposit_pct=30)
        self.assertEqual((q["total"], q["deposit"], q["balance"]), (13900, 4170, 9730))
        self.assertFalse(q["minimum_applies"])

    def test_minimum_spend(self):
        q = ec.quote(40, per_guest=95, min_spend=6000)
        self.assertTrue(q["minimum_applies"])
        self.assertEqual(q["total"], 6000)

    def test_range_and_budget(self):
        r = ec.analyse(DE, TODAY, per_guest=85)
        self.assertEqual(r["quote"]["total"], 8500)
        self.assertEqual(r["quote"]["low_guests_total"], 6800)
        r = ec.analyse(FR, TODAY, per_guest=95, fixed=2500)
        self.assertEqual(r["budget_vs_quote"], 1100)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            ec.quote(0, per_guest=10)


class Cli(unittest.TestCase):
    def test_cli_runs(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "e.txt")
            open(p, "w", encoding="utf-8").write(FR)
            out = subprocess.run([sys.executable, "-I", os.path.join(SCRIPT_DIR, "enquiry_check.py"), p,
                                  "--per-guest", "95", "--today", "2026-12-04"],
                                 capture_output=True, text=True, check=True).stdout
            self.assertIn("Sat 2027-06-12", out)
            self.assertIn("total 11,400.00", out)


if __name__ == "__main__":
    unittest.main()
