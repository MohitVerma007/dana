import unittest
import logic
A = dict(acquisition_pct=2, selling_pct=7, monthly_holding=1800, holding_months=6, fixed_costs=3000, target_profit=30000)

class LogicTest(unittest.TestCase):
    def test_profit(self):
        self.assertAlmostEqual(logic.profit(300000, 180000, 30000, A), 51600)
    def test_mao_gives_target_profit(self):
        self.assertAlmostEqual(logic.profit(300000, logic.mao(300000, 30000, A), 30000, A), 30000)
    def test_verdicts(self):
        v = lambda offer, best, photos=4, major=(): logic.verdict(200000, offer, best, photos, list(major))[0]
        self.assertEqual(v(210000, 220000), "SHORTLIST")
        self.assertEqual(v(180000, 190000), "NEGOTIATE")
        self.assertEqual(v(100000, 120000), "PASS")
        self.assertEqual(v(210000, 220000, photos=2), "INSPECT")
        self.assertEqual(v(210000, 220000, major=["flood damage"]), "INSPECT")
        self.assertEqual(v(100000, 120000, photos=1), "PASS")
    def test_missing_and_low_photos(self):
        d = logic.deals()[0]
        for photos in ([], d["photos"][:1]):
            r = logic.analyse(dict(d, photos=photos))
            self.assertEqual(r["confidence"], "Low")
            self.assertIn(r["verdict"], ("INSPECT", "PASS"))
    def test_inputs(self):
        self.assertEqual(logic.number("$1,85,000.50"), 185000.5)
        self.assertEqual(logic.number("185,000"), 185000)
        for bad in ("", "abc", "-5", "nan", "inf", "1e9", "9"*400):
            with self.assertRaises(ValueError, msg=bad):
                logic.number(bad)
    def test_override_and_all_deals(self):
        self.assertEqual(logic.analyse(logic.deals()[0], {"arv": "3,00,000"})["arv"]["base"], 300000)
        self.assertEqual(len(logic.ranked()), 20)

if __name__ == "__main__":
    unittest.main()
