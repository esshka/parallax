#!/usr/bin/env python3
"""Validate a Parallax case and render an offline dashboard and Markdown brief."""
import argparse
from datetime import date
import html
from itertools import combinations, permutations
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "dashboard.html"
MODES = {"diagnose", "decide", "forecast", "review"}
CONFLICT_POINTS = {"fit": 0, "neutral": 0, "conflict": 1, "strong-conflict": 2}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def object_fields(obj, path, strings, required="", optional=""):
    require(isinstance(obj, dict), f"{path} must be an object")
    fields = set(strings.split() + required.split())
    missing = fields - obj.keys()
    unknown = obj.keys() - fields - set(optional.split())
    require(not missing, f"{path} missing {sorted(missing)}")
    require(not unknown, f"{path} unknown fields {sorted(unknown)}")
    for field in strings.split():
        prose(obj[field], f"{path}.{field}")


def prose(s, path):
    require(isinstance(s, str) and s.strip() and "\x00" not in s,
            f"{path} must be nonempty plain text")
    s.encode("utf-8")


def as_date(s, path):
    try:
        result = date.fromisoformat(s)
        require(result.isoformat() == s, path)
        return result
    except ValueError:
        raise ValueError(f"{path} must be a calendar date in YYYY-MM-DD") from None


def check_ratings(ratings, ids, decision, path):
    require(isinstance(ratings, dict) and ratings.keys() == ids,
            f"{path} must map exactly {sorted(ids)}")
    for key, value in ratings.items():
        ok = value is None or ((type(value) is int and 0 <= value <= 4) if decision else (
            isinstance(value, str) and value in CONFLICT_POINTS))
        require(ok, f"{path}.{key} invalid for {'decide' if decision else 'evidence'} modes")


def refutes(row, key):
    return row["kind"] in {"observation", "inference"} and row["ratings"][key] == "strong-conflict"


def validate(d):
    object_fields(d, "case", "title mode question as_of scope",
                  "version judgment alternatives rows checks actions", "scenario scenario_ratings screened_out related forecast review illustrative")
    require(type(d.get("illustrative", False)) is bool, "illustrative must be true or false")
    require(type(d["version"]) is int and d["version"] == 1, "version must be 1")
    mode = d["mode"]
    require(mode in MODES, f"mode must be one of {sorted(MODES)}")
    decision = mode == "decide"
    cutoff = as_date(d["as_of"], "as_of")
    object_fields(d["judgment"], "judgment", "summary confidence rationale caveat")
    require(d["judgment"]["confidence"] in {"low", "moderate", "high"},
            "judgment.confidence must be low, moderate or high")
    for key, fields in (("forecast", "event deadline resolution base_rate estimate"),
                        ("review", "original outcome lesson")):
        require((key in d) == (mode == key), f"{key} object required only for {key} mode")
        if key in d:
            object_fields(d[key], key, fields)
    if mode == "forecast":
        require(as_date(d["forecast"]["deadline"], "deadline") > cutoff,
                "deadline must be after as_of")
    for key in ("alternatives", "rows", "checks", "actions", "screened_out", "related"):
        n = 2 if key == "alternatives" else 1
        optional = key in {"screened_out", "related"} and key not in d
        require(optional or isinstance(d[key], list) and len(d[key]) >= n,
                f"{key} must be an array with at least {n} entries")
    for key, fields in (("checks", "risk test"), ("actions", "action when trigger"),
                        ("screened_out", "label why"), ("related", "label href")):
        for i, item in enumerate(d.get(key, [])):
            object_fields(item, f"{key}[{i}]", fields)
    for i, link in enumerate(d.get("related", [])):
        require(re.fullmatch(r"(\.\./)*[\w-][\w.-]*(/[\w-][\w.-]*)*\.html", link["href"]),
                f"related[{i}].href must be a relative path such as ../action/dashboard.html")
    ids, labels = set(), set()
    for i, a in enumerate(d["alternatives"]):
        path = f"alternatives[{i}]"
        object_fields(a, path, "id label case challenge", optional="blocked" if decision else "rejected likelihood")
        require(re.fullmatch("[a-z][a-z0-9-]*", a["id"]) and a["id"] not in ids,
                f"{path}.id must be a unique lowercase slug")
        label = a["label"].strip().casefold()
        require(label not in labels, f"{path}.label must be distinct")
        ids.add(a["id"])
        labels.add(label)
        for key in ("blocked", "rejected"):
            if key in a:
                prose(a[key], f"{path}.{key}")
        if "likelihood" in a:
            v = a["likelihood"]
            require(isinstance(v, list) and len(v) == 2 and all(type(n) is int for n in v)
                    and 0 <= v[0] <= v[1] <= 100,
                    f"{path}.likelihood must be [low, high] in whole percent from 0 through 100")
    require(sum(a.get("likelihood", [0])[0] for a in d["alternatives"]) <= 100,
            "likelihood lows add up to more than 100. Make the alternatives mutually exclusive")
    kinds = {"criterion"} if decision else {"observation", "inference", "assumption", "gap"}
    for i, r in enumerate(d["rows"]):
        path = f"rows[{i}]"
        object_fields(r, path, "label kind source why", "weight ratings", "url")
        require(r["kind"] in kinds, f"{path}.kind must be one of {sorted(kinds)}")
        require(type(r["weight"]) is int and 1 <= r["weight"] <= 5,
                f"{path}.weight must be an integer from 1 through 5")
        if "url" in r:
            u = r["url"]
            prose(u, path + ".url")
            url = urlsplit(u)
            require(url.scheme in ("http", "https") and url.hostname and not url.username
                    and not re.search(r'[\s<>"\\]', u), f"{path}.url must be an HTTP(S) source URL")
        check_ratings(r["ratings"], ids, decision, path + ".ratings")
    for a in d["alternatives"]:
        require("rejected" not in a or any(refutes(r, a["id"]) for r in d["rows"]),
                f"{a['id']} is rejected without a strong-conflict on an observation or inference. "
                "An unproven alternative stays in the comparison")
    if "scenario" in d:
        weights = d["scenario"]
        require(isinstance(weights, list) and len(weights) == len(d["rows"])
                and all(type(w) is int and 0 <= w <= 5 for w in weights),
                "scenario must have one integer from 0 through 5 per row")
    if "scenario_ratings" in d:
        changed = d["scenario_ratings"]
        require(isinstance(changed, list) and len(changed) == len(d["rows"]),
                "scenario_ratings must have one ratings object per row")
        for i, ratings in enumerate(changed):
            check_ratings(ratings, ids, decision, f"scenario_ratings[{i}]")


def current(d):
    """The case with its saved scenario applied, and the weights in force."""
    ratings = d.get("scenario_ratings", [r["ratings"] for r in d["rows"]])
    rows = [{**r, "ratings": v} for r, v in zip(d["rows"], ratings)]
    return {**d, "rows": rows}, d.get("scenario", [r["weight"] for r in d["rows"]])


def set_aside(d, row):
    """Equally expected under every alternative, so it cannot separate them (Heuer, p. 103)."""
    return d["mode"] != "decide" and set(row["ratings"].values()) in ({"fit"}, {"neutral"})


def excluded(d, a, weights):
    # A rejection lapses when a scenario removes all the evidence behind it.
    return "blocked" in a or ("rejected" in a and any(
        w and refutes(r, a["id"]) for w, r in zip(weights, d["rows"])))


def what_if(d, weights, text):
    """Apply edits such as "2=0 6.mixed=fit" to a copy of the case."""
    rows, weights = [{**r, "ratings": dict(r["ratings"])} for r in d["rows"]], list(weights)
    for edit in text.replace(",", " ").split():
        m = re.fullmatch(r"(\d{1,4})(?:\.([a-z][a-z0-9-]*))?=([a-z0-9-]+)", edit)
        require(m and 1 <= int(m[1]) <= len(rows) and (m[2] or re.fullmatch("[0-5]", m[3])),
                f"--try {edit!r} must look like 2=0 or 2.alternative-id=rating, for rows 1 through {len(rows)}")
        i = int(m[1]) - 1
        if m[2]:
            rows[i]["ratings"][m[2]] = None if m[3] == "unknown" else int(m[3]) if m[3].isdigit() else m[3]
            check_ratings(rows[i]["ratings"], {a["id"] for a in d["alternatives"]},
                          d["mode"] == "decide", f"--try row {i+1}")
        else:
            weights[i] = int(m[3])
    return {**d, "rows": rows}, weights


def tally(d, weights):
    """Point bounds for every alternative still in the ranking."""
    decision = d["mode"] == "decide"
    total = sum(weights)
    scores = {}
    for a in d["alternatives"]:
        if total == 0 or excluded(d, a, weights):
            continue
        lo = hi = 0
        for w, row in zip(weights, d["rows"]):
            v = row["ratings"][a["id"]]
            if v is None:
                hi += w * (4 if decision else 1)
            else:
                points = w * (v if decision else CONFLICT_POINTS[v])
                lo += points
                hi += points
        scores[a["id"]] = (lo, hi)
    return scores


def compare(d, weights):
    decision = d["mode"] == "decide"
    total, scores = sum(weights), tally(d, weights)
    if total == 0:
        status = "No active rows"
    elif not scores:
        status = "All options excluded" if decision else "All alternatives rejected"
    elif len(scores) == 1:
        status = "Only one eligible option" if decision else "Only one not rejected · " + next(
            a["label"] for a in d["alternatives"] if a["id"] in scores)
    else:
        status = "No clear lead"
        for a in d["alternatives"]:
            key = a["id"]
            if key not in scores:
                continue
            lo, hi = scores[key]
            if all((lo > v[1] if decision else hi < v[0])
                   for k, v in scores.items() if k != key):
                status = ("Highest score · " if decision else "Fewest conflict points · ") + a["label"]
        best = min(hi for _, hi in scores.values())
        weaker = [a["label"] for a in d["alternatives"] if a["id"] in scores and scores[a["id"]][0] > best]
        if not decision and status == "No clear lead" and weaker:
            status += " · Weaker: " + ", ".join(weaker)
    def display(pair):
        def number(n):
            if not decision:
                return str(n)
            tenths = (500 * n + total) // (2 * total)
            return f"{tenths // 10}.{tenths % 10}"
        return "–".join(map(number, sorted(set(pair))))
    return status, {k: display(pair) for k, pair in scores.items()}


def removals(d, weights):
    """The comparison without each row that can matter, then without all unresolved rows."""
    active = [i for i, w in enumerate(weights) if w and not set_aside(d, d["rows"][i])]
    gaps = [i for i in active if set(d["rows"][i]["ratings"].values()) == {None}]
    tests = [(f"row {i+1}", [i]) for i in active]
    if len(gaps) > 1:
        tests.append((f"all {len(gaps)} unknown rows", gaps))
    for name, drop in tests:
        yield name, *compare(d, [0 if i in drop else w for i, w in enumerate(weights)])


def score_list(d, scores):
    return " · ".join(a["label"] + " " + scores[a["id"]]
                      for a in d["alternatives"] if a["id"] in scores)


def likelihoods(d):
    def span(a):
        if "likelihood" not in a:
            return "not stated"
        return "–".join(map(str, sorted(set(a["likelihood"])))) + "%"
    return " · ".join(a["label"] + " " + span(a) for a in d["alternatives"])


def notes(d, today):
    """Open points in the reasoning. They never block rendering."""
    if d["mode"] == "decide":
        return []
    alts, found = d["alternatives"], []
    missing = [a["label"] for a in alts if "likelihood" not in a]
    if missing:
        found.append("State a likelihood range for " + ", ".join(missing) + ".")
    if "forecast" in d and date.fromisoformat(d["forecast"]["deadline"]) < today:
        found.append("The deadline has passed. If the outcome is known, use review mode.")
    scores = tally(d, [r["weight"] for r in d["rows"]])
    out = (float("inf"), float("inf"))
    for a, b in permutations(alts, 2):
        if (a.get("likelihood", [0])[0] > b.get("likelihood", [100])[-1]
                and scores.get(a["id"], out)[0] > scores.get(b["id"], out)[1]):
            found.append(f"{a['label']} is judged more likely than {b['label']} but does worse in the matrix. "
                         "Add the missing factor as a row or revise the likelihood (p. 105).")
    for a, b in combinations(alts, 2):
        if all(r["ratings"][a["id"]] == r["ratings"][b["id"]] for r in d["rows"]):
            found.append(f"No row separates {a['label']} from {b['label']}. "
                         "Add evidence that does, or combine them (p. 103).")
    return found


def md(value):
    text = html.escape(" ".join(str(value).split()), quote=False)
    return re.sub(r"([\\|*_~" + chr(96) + r"\[\]#!>])", r"\\\1", text)


def brief(d):
    decision = d["mode"] == "decide"
    base = [r["weight"] for r in d["rows"]]
    now, cur = current(d)
    status, scores = compare(now, cur)
    j = d["judgment"]
    label = "Illustrative case · " if d.get("illustrative") else ""
    lines = [f"# {md(d['title'])}", f"{label}{d['mode'].title()} · {d['as_of']}",
             md(d["question"]), md(d["scope"]),
             *(["**Related** · " + " · ".join(f"[{md(r['label'])}]({r['href']})" for r in d["related"])]
               if "related" in d else []),
             "## Original judgment", md(j["summary"]),
             f"**{j['confidence'].title()} confidence.** {md(j['rationale'])}", md(j["caveat"])]
    if not decision:
        lines.append("**Judged likelihood** · " + md(likelihoods(d)))
    if "forecast" in d:
        f = d["forecast"]
        lines.extend(["## Forecast", f"**By {f['deadline']}** · {md(f['event'])}",
                      "**Estimate** · " + md(f["estimate"]), "**Reference class** · " + md(f["base_rate"]),
                      "**Resolution** · " + md(f["resolution"])])
    if "review" in d:
        r = d["review"]
        lines.extend(["## Prior record and later outcome", "**Original** · " + md(r["original"]),
                      "**Outcome** · " + md(r["outcome"]), "**Lesson** · " + md(r["lesson"])])
    lines += ["## Comparison", f"**{md(status)}**",
              ("Higher scores are preferred. Scores are weighted ratings scaled from 0 to 100."
               if decision else "Lower weighted conflict totals indicate fewer recorded contradictions. "
               "Compatible and neutral observations add zero. A strong conflict counts double. "
               "This is a rough first ranking."),
              "Ranges bound missing ratings. These values do not estimate probabilities."]
    if cur != base or now["rows"] != d["rows"]:
        lines.append(f"**Saved scenario.** Original comparison · {md(compare(d, base)[0])}. "
                     "The written judgment remains the original assessment.")
    alts = d["alternatives"]
    for a in alts:
        rejected = "rejected" in a and excluded(now, a, cur)
        score = ("Excluded · " + md(a["blocked"]) if "blocked" in a else
                 "Rejected" if rejected else scores.get(a["id"], "—"))
        lines += [f"### {md(a['label'])} · {score}", md(a["case"]), "**Challenge** · " + md(a["challenge"])]
        if "rejected" in a:
            lines.append("**Rejected** · " + md(a["rejected"]) + (
                "" if rejected else " The saved scenario removes the evidence behind this rejection."))
    if "screened_out" in d:
        lines.append("### Screened out before the comparison")
        lines += [f"**{md(s['label'])}** · {md(s['why'])}" for s in d["screened_out"]]
    header = ["Row", "Weight"] + [md(a["label"]) for a in alts]
    def row(fields):
        return "| " + " | ".join(fields) + " |"
    matrix = [row(header), row(["---"] * len(header))]
    details, aside = [], []
    def cell(old, new):
        old, new = ("?" if v is None else str(v) for v in (old, new))
        return new if old == new else f"{old} → {new}"
    for i, (r, new, w) in enumerate(zip(d["rows"], now["rows"], cur)):
        label = f"{i+1}. {md(r['label'])}"
        if set_aside(d, r) and set_aside(now, new):
            aside.append(f"- {label} · {next(iter(r['ratings'].values()))} for every alternative")
        else:
            matrix.append(row([label, cell(base[i], w)] + [
                cell(r["ratings"][a["id"]], new["ratings"][a["id"]]) for a in alts]))
        source = md(r["source"]) + (f" · <{r['url']}>" if r.get("url") else "")
        details += [f"**{label}** · {r['kind']}", md(r["why"]), f"Source · {source}"]
    stress = []
    for name, result, after in removals(now, cur):
        detail = " — " + md(score_list(d, after)) if after else ""
        result = md(result) if result == status else f"**{md(result)}**"
        stress.append(f"- Without {name} → {result}{detail}")
    lines += ["## Matrix", "\n".join(matrix) if len(matrix) > 2 else "No row separates the alternatives.",
              "Weight 0 disables a row. A question mark indicates an unknown."]
    if aside:
        lines += ["### Set aside · no diagnostic value", "\n".join(aside),
                  "These rows were considered. They cannot separate the alternatives."]
    lines += ["## Row rationale and sources", *details, "## Removing one row at a time",
              "\n".join(stress) or "No active row affects the comparison.",
              "Bold marks a changed result.", "## Assumptions and bias checks"]
    lines += [f"**{md(c['risk'])}** · {md(c['test'])}" for c in d["checks"]]
    lines.append("## Next checks")
    lines += [f"**{md(a['when'])}** · {md(a['action'])} {md(a['trigger'])}" for a in d["actions"]]
    return "\n\n".join(lines) + "\n"


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"Duplicate JSON key {k!r}")
        result[k] = v
    return result


def render(d):
    data = json.dumps(d, ensure_ascii=True, allow_nan=False)
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return TEMPLATE.read_text(encoding="utf-8").replace("__CASE_JSON__", data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--try", dest="tries", action="append", default=[], metavar="EDITS",
                        help='what-if comparison such as "2=0 6.mixed=fit" (row=weight, row.alternative=rating)')
    args = parser.parse_args()
    try:
        d = json.loads(args.case.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        validate(d)
        now, weights = current(d)
        status, scores = compare(now, weights)
        print(f"{status} · {json.dumps(scores, ensure_ascii=False)}")
        swings = [(n, s, after) for n, s, after in removals(now, weights) if s != status]
        for name, changed, after in swings:
            print(f"Without {name} · {changed} · {score_list(d, after)}")
        if not swings:
            print("Removing a row does not change the result.")
        if args.check:
            for i, (r, w) in enumerate(zip(d["rows"], weights)):
                print(f"Row {i+1} · weight {w} · {r['label']}")
        for text in args.tries:
            changed, after = compare(*what_if(now, weights, text))
            print(f"Try {text} · {changed} · {score_list(d, after)}")
        for note in notes(d, date.today()):
            print("Note · " + note)
        if args.check:
            return 0
        folder = args.output_dir or args.case.parent
        files = {folder / "dashboard.html": render(d), folder / "brief.md": brief(d)}
        for path in files:
            require(not path.is_symlink() and path.resolve() != args.case.resolve(),
                    f"Refusing unsafe output path {path}")
            require(not path.exists() or (args.replace and path.is_file() and not path.samefile(args.case)),
                    f"{path} exists. Choose --output-dir or --replace for generated files.")
        folder.mkdir(parents=True, exist_ok=True)
        for path, content in files.items():
            with path.open("w" if args.replace else "x", encoding="utf-8") as f:
                f.write(content)
            print(path.resolve())
        return 0
    except (OSError, ValueError) as e:
        print(f"Parallax error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
