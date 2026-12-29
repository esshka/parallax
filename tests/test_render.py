"""Run with python3 -B -m unittest discover -s tests from the repository root."""
from copy import deepcopy
from datetime import date
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins" / "parallax" / "skills" / "parallax"
sys.path.insert(0, str(SKILL / "scripts"))
import render


def load(name):
    return json.loads((SKILL / "references" / name).read_text(encoding="utf-8"))


def case(ratings, kinds=None, weights=None):
    """An evidence case with one rating string per row: + fit, - conflict, = strong conflict, 0 neutral, ? unknown."""
    d = load("example-diagnose.json")
    names = {"+": "fit", "-": "conflict", "=": "strong-conflict", "0": "neutral", "?": None}
    ids = [f"h{i + 1}" for i in range(len(ratings[0]))]
    d.pop("screened_out")
    d["alternatives"] = [{"id": k, "label": k.upper(), "case": "c", "challenge": "c"} for k in ids]
    d["rows"] = [{"label": f"E{i + 1}", "kind": (kinds or {}).get(i, "observation"), "source": "s", "why": "w",
                  "weight": (weights or [1] * len(ratings))[i], "ratings": {k: names[c] for k, c in zip(ids, row)}}
                 for i, row in enumerate(ratings)]
    return d


def run(d):
    render.validate(d)
    return render.compare(*render.current(d))


class RenderTest(unittest.TestCase):
    def test_heuer_figure_15(self):
        d = case(["+++", "++-", "++-", "-++", "-++", "=++"], {2: "assumption", 5: "assumption"})
        self.assertEqual(run(d), ("Fewest conflict points · H2", {"h1": "4", "h2": "0", "h3": "2"}))
        self.assertIn("- 1. E1 · fit for every alternative", render.brief(d))
        self.assertNotIn("Without row 1 ", render.brief(d))
        d["scenario"] = [1, 1, 1, 1, 1, 0]
        self.assertEqual(run(d)[1], {"h1": "2", "h2": "0", "h3": "2"})

    def test_one_disproof_beats_several_weak_conflicts(self):
        d = case(["=+", "+-", "+-", "+-"], weights=[2, 2, 2, 2])
        self.assertEqual(run(d)[0], "Fewest conflict points · H1")
        d["alternatives"][0]["rejected"] = "The ledger rules it out"
        self.assertEqual(run(d), ("Only one not rejected · H2", {"h2": "6"}))
        self.assertIn("### H1 · Rejected", render.brief(d))
        d["scenario"] = [0, 2, 2, 2]
        self.assertEqual(run(d)[0], "Fewest conflict points · H1")
        self.assertIn("removes the evidence behind this rejection", render.brief(d))

    def test_unproven_alternatives_cannot_be_rejected(self):
        for rows, kinds in ((["-+"], {}), (["?+"], {0: "gap"}), (["=+"], {0: "assumption"}), (["=+"], {0: "gap"})):
            d = case(rows, kinds)
            d["alternatives"][0]["rejected"] = "No sign of it"
            with self.assertRaises(ValueError):
                render.validate(d)

    def test_weaker_alternatives_are_named_and_their_loss_is_visible(self):
        d = case(["++-", "???"], {1: "gap"}, [3, 2])
        self.assertEqual(run(d)[0], "No clear lead · Weaker: H3")
        self.assertIn("- Without row 1 → **No clear lead**", render.brief(d))
        d["rows"][1]["weight"] = 3
        self.assertEqual(run(d)[0], "No clear lead")

    def test_likelihood(self):
        d = case(["+-"])
        self.assertIn("H1 not stated", render.brief(d))
        d["alternatives"][0]["likelihood"], d["alternatives"][1]["likelihood"] = [60, 80], [20, 20]
        render.validate(d)
        self.assertIn("H1 60–80% · H2 20%", render.brief(d))
        for bad in ([80, 60], [0, 101], [True, 5], [10.5, 20], [50], "60%", [90, 95]):
            d["alternatives"][0]["likelihood"] = bad
            with self.assertRaises(ValueError):
                render.validate(d)
        decision = load("example.json")
        decision["alternatives"][0]["likelihood"] = [10, 20]
        with self.assertRaises(ValueError):
            render.validate(decision)

    def test_notes_point_at_gaps_in_the_reasoning(self):
        d = case(["++-", "++-"])
        d["alternatives"][2]["likelihood"] = [60, 70]
        d["alternatives"][0]["likelihood"] = [10, 20]
        found = render.notes(d, date(2026, 1, 1))
        self.assertEqual([n.split(".")[0] for n in found], [
            "State a likelihood range for H2",
            "H3 is judged more likely than H1 but does worse in the matrix",
            "No row separates H1 from H2"])
        for name in ("example-diagnose.json", "example-forecast.json", "example.json"):
            self.assertEqual(render.notes(load(name), date(2026, 1, 1)), [])
        self.assertIn("deadline has passed", render.notes(load("example-forecast.json"), date(2027, 1, 1))[0])

    def test_what_if(self):
        d = load("example-diagnose.json")
        self.assertEqual(render.compare(*render.what_if(*render.current(d), "2=0, 6.mixed=fit"))[1],
                         {"tracking": "0–2", "mixed": "0–2", "checkout": "1–3"})
        self.assertEqual(render.compare(*render.what_if(*render.current(d), "7.tracking=unknown 7.mixed=fit"))[1]["mixed"], "1")
        self.assertEqual(d, load("example-diagnose.json"))
        for bad in ("0=1", "8=1", "2=6", "2.nobody=fit", "2.mixed=3", "2.mixed=good", "row 2", "2.mixed"):
            with self.assertRaises(ValueError, msg=bad):
                render.what_if(*render.current(d), bad)

    def test_unknown_rows_are_also_removed_together(self):
        d = case(["+-", "??", "??"], {1: "gap", 2: "gap"})
        tests = {name: status for name, status, _ in render.removals(*render.current(d))}
        self.assertEqual(tests, {"row 1": "No clear lead", "row 2": "No clear lead", "row 3": "No clear lead",
                                 "all 2 unknown rows": "Fewest conflict points · H1"})

    def test_related_links_stay_relative(self):
        d = case(["+-"])
        for href in ("../action/dashboard.html", "../../причина-1/dashboard.html", "dashboard.html"):
            d["related"] = [{"label": "Action", "href": href}]
            render.validate(d)
            self.assertIn(f"[Action]({href})", render.brief(d))
        for href in ("https://a.b/x.html", "//a.b/x.html", "/etc/x.html", "javascript:x.html", "../a b/x.html", "..//x.html", "x.html?q"):
            d["related"] = [{"label": "Action", "href": href}]
            with self.assertRaises(ValueError, msg=href):
                render.validate(d)

    def test_saved_ratings_change_the_scenario_only(self):
        d = case(["+-", "++"])
        d["scenario_ratings"] = [{"h1": "conflict", "h2": "fit"}, {"h1": "fit", "h2": "fit"}]
        self.assertEqual(run(d)[0], "Fewest conflict points · H2")
        text = render.brief(d)
        self.assertIn("Original comparison · Fewest conflict points · H1", text)
        self.assertIn("| fit → conflict | conflict → fit |", text)
        d["scenario_ratings"][0]["h1"] = 3
        with self.assertRaises(ValueError):
            render.validate(d)

    def test_examples_and_public_demos_match(self):
        for name, folder in (("example.json", "demo"), ("example-diagnose.json", "demo/diagnose")):
            d = load(name)
            render.validate(deepcopy(d))
            demo = ROOT / "docs" / folder
            self.assertEqual(json.loads((demo / "analysis.json").read_text(encoding="utf-8")), d)
            self.assertEqual((demo / "brief.md").read_text(encoding="utf-8"), render.brief(d))
            self.assertEqual((demo / "dashboard.html").read_text(encoding="utf-8"), render.render(d))


if __name__ == "__main__":
    unittest.main()
