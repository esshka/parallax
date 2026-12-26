#!/usr/bin/env python3
"""Validate a Parallax case and render an offline dashboard and Markdown brief."""
import argparse
from datetime import date
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "dashboard.html"
MODES = {"diagnose", "decide", "forecast", "review"}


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


def validate(d):
    object_fields(d, "case", "title mode question as_of scope",
                  "version judgment alternatives rows checks actions", "scenario forecast review illustrative")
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
    for key in ("alternatives", "rows", "checks", "actions"):
        n = 2 if key == "alternatives" else 1
        require(isinstance(d[key], list) and len(d[key]) >= n,
                f"{key} must be an array with at least {n} entries")
    for key, fields in (("checks", "risk test"), ("actions", "action when trigger")):
        for i, item in enumerate(d[key]):
            object_fields(item, f"{key}[{i}]", fields)
    ids, labels = set(), set()
    for i, a in enumerate(d["alternatives"]):
        path = f"alternatives[{i}]"
        object_fields(a, path, "id label case challenge", optional="blocked" if decision else "")
        require(re.fullmatch("[a-z][a-z0-9-]*", a["id"]) and a["id"] not in ids,
                f"{path}.id must be a unique lowercase slug")
        label = a["label"].strip().casefold()
        require(label not in labels, f"{path}.label must be distinct")
        ids.add(a["id"])
        labels.add(label)
        if "blocked" in a:
            prose(a["blocked"], path + ".blocked")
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
        require(isinstance(r["ratings"], dict) and r["ratings"].keys() == ids,
                f"{path}.ratings must map exactly {sorted(ids)}")
        for key, value in r["ratings"].items():
            if value is None:
                continue
            ok = (type(value) is int and 0 <= value <= 4) if decision else (
                isinstance(value, str) and value in {"fit", "conflict", "neutral"})
            require(ok, f"{path}.ratings.{key} invalid for {mode} mode")
    if "scenario" in d:
        weights = d["scenario"]
        require(isinstance(weights, list) and len(weights) == len(d["rows"])
                and all(type(w) is int and 0 <= w <= 5 for w in weights),
                "scenario must have one integer from 0 through 5 per row")


def compare(d, weights):
    decision = d["mode"] == "decide"
    total = sum(weights)
    scores = {}
    for a in d["alternatives"]:
        if a.get("blocked") or total == 0:
            continue
        lo = hi = 0
        for w, row in zip(weights, d["rows"]):
            v = row["ratings"][a["id"]]
            if v is None:
                hi += w * (4 if decision else 1)
            else:
                points = w * (v if decision else int(v == "conflict"))
                lo += points
                hi += points
        scores[a["id"]] = (lo, hi)
    if total == 0:
        status = "No active rows"
    elif not scores:
        status = "All options excluded"
    elif len(scores) == 1:
        status = "Only one eligible option"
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
    def display(pair):
        def number(n):
            if not decision:
                return str(n)
            tenths = (500 * n + total) // (2 * total)
            return f"{tenths // 10}.{tenths % 10}"
        return "–".join(map(number, sorted(set(pair))))
    return status, {k: display(pair) for k, pair in scores.items()}


def score_list(d, scores):
    return " · ".join(a["label"] + " " + scores[a["id"]]
                      for a in d["alternatives"] if a["id"] in scores)


def md(value):
    text = html.escape(" ".join(str(value).split()), quote=False)
    return re.sub(r"([\\|*_~" + chr(96) + r"\[\]#!>])", r"\\\1", text)


def brief(d):
    decision = d["mode"] == "decide"
    base = [r["weight"] for r in d["rows"]]
    cur = d.get("scenario", base)
    status, scores = compare(d, cur)
    j = d["judgment"]
    label = "Illustrative case · " if d.get("illustrative") else ""
    lines = [f"# {md(d['title'])}", f"{label}{d['mode'].title()} · {d['as_of']}",
             md(d["question"]), md(d["scope"]), "## Original judgment", md(j["summary"]),
             f"**{j['confidence'].title()} confidence.** {md(j['rationale'])}", md(j["caveat"])]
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
               "Compatible and neutral observations add zero."),
              "Ranges bound missing ratings. These values do not estimate probabilities."]
    if cur != base:
        lines.append(f"**Saved scenario.** Original comparison · {md(compare(d, base)[0])}. "
                     "The written judgment remains the original assessment.")
    alts = d["alternatives"]
    for a in alts:
        score = "Excluded · " + md(a["blocked"]) if "blocked" in a else scores.get(a["id"], "—")
        lines += [f"### {md(a['label'])} · {score}", md(a["case"]), "**Challenge** · " + md(a["challenge"])]
    header = ["Row", "Weight"] + [md(a["label"]) for a in alts]
    def row(fields):
        return "| " + " | ".join(fields) + " |"
    matrix = [row(header), row(["---"] * len(header))]
    details, stress = [], []
    for i, (r, w) in enumerate(zip(d["rows"], cur)):
        label = f"{i+1}. {md(r['label'])}"
        ratings = [r["ratings"][a["id"]] for a in alts]
        weight = str(w) if w == base[i] else f"{base[i]} → {w}"
        matrix.append(row([label, weight] + ["?" if v is None else str(v) for v in ratings]))
        source = md(r["source"]) + (f" · <{r['url']}>" if r.get("url") else "")
        details += [f"**{label}** · {r['kind']}", md(r["why"]), f"Source · {source}"]
        if w:
            result, after = compare(d, cur[:i]+[0]+cur[i+1:])
            detail = " — " + md(score_list(d, after)) if after else ""
            stress.append("- Without row " + str(i+1) + " → " + md(result) + detail)
    lines += ["## Matrix", "\n".join(matrix), "Weight 0 disables a row. A question mark indicates an unknown.",
              "## Row rationale and sources", *details, "## Removing one row at a time",
              "\n".join(stress) or "All rows are disabled.", "## Assumptions and bias checks"]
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
    args = parser.parse_args()
    try:
        d = json.loads(args.case.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        validate(d)
        weights = d.get("scenario", [r["weight"] for r in d["rows"]])
        status, scores = compare(d, weights)
        print(f"{status} · {json.dumps(scores, ensure_ascii=False)}")
        for i, w in enumerate(weights):
            if w:
                changed, after = compare(d, weights[:i]+[0]+weights[i+1:])
                if changed != status or (status == "No clear lead" and after != scores):
                    print(f"Without row {i+1} · {changed} · {score_list(d, after)}")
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
