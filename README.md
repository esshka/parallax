# Parallax

**[Visit the Parallax website](https://esshka.github.io/parallax/)** · [Interactive dashboard demo](https://esshka.github.io/parallax/demo/dashboard.html) · [MIT License](LICENSE)

**Find out what would change your conclusion.** Parallax is a skill and plugin for Codex and Claude Code. Give it a question, evidence and constraints. It compares alternatives, explains the strongest objection to each and builds an interactive dashboard you can open offline.

The included [support backlog example](plugins/parallax/skills/parallax/references/example.json) puts a specialist rotation just ahead of contractors. Uncheck **Budget remaining** in the dashboard and contractors take the lead. The original recommendation stays visible so you can see which preference drove it.

## Install from GitHub

You need Codex or Claude Code and Python 3.9+ on the machine that generates the dashboard. The renderer uses only the Python standard library. Viewing a generated report requires a browser with JavaScript enabled.

Run the commands for your agent from any directory. The CLI fetches Parallax directly from GitHub. No manual clone is required.

### Codex plugin

```sh
codex plugin marketplace add esshka/parallax
codex plugin add parallax@parallax-tools
```

Run `codex plugin list --marketplace parallax-tools` to check that Parallax is installed and enabled. Start a fresh Codex session and invoke **`$parallax:parallax`**. See the [Codex plugin guide](https://developers.openai.com/plugins/build/plugins).

### Claude Code plugin

Use the HTTPS command to register the marketplace and install the plugin in one step.

```sh
claude plugin install parallax --marketplace https://github.com/esshka/parallax.git
```

If your CLI lacks the `--marketplace` option, run these two commands instead.

```sh
claude plugin marketplace add esshka/parallax
claude plugin install parallax@parallax-tools
```

Run `claude plugin details parallax@parallax-tools` to check that the plugin provides the `parallax` skill. Start a fresh Claude Code session and invoke **`/parallax:parallax`**. See the [Claude Code plugin guide](https://code.claude.com/docs/en/plugins).

## Local alternatives

If you installed from GitHub, skip to [usage examples](#usage-examples). For development, run the commands below from the root of a local checkout in a macOS or Linux shell. To try the Claude Code plugin for one session, run `claude --plugin-dir ./plugins/parallax`.

### Standalone skill

This checkout already includes project links for both agents. Open it in a new session and use **`$parallax`** in Codex or **`/parallax`** in Claude Code.

To make the standalone skill available in other projects, run the matching block from this repository. The links follow updates to your checkout.

**[Codex](https://developers.openai.com/codex/skills/)**

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/plugins/parallax/skills/parallax" "$HOME/.agents/skills/"
```

**[Claude Code](https://code.claude.com/docs/en/skills)**

```sh
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD/plugins/parallax/skills/parallax" "$HOME/.claude/skills/"
```

For a single project or a system without symbolic links, copy the complete [skill directory](plugins/parallax/skills/parallax/) into that project's `.agents/skills/parallax/` or `.claude/skills/parallax/`. Check that `SKILL.md` sits directly inside `parallax/`.

## Usage examples

Paste a prompt into the agent's chat. The examples use the plugin commands. For a standalone installation, substitute the short command above. Either agent supports all four workflows.

### Codex · diagnose an unexpected change

```text
$parallax:parallax Our checkout dashboard shows 160 completions from 1,000 starts,
down from 240 last Friday. Settled orders only fell from 238 to 235. We changed
both the checkout form and event tracking this morning. Compare reporting loss,
a real conversion drop and a mix of both. What should we check in the next hour?
```

### Claude Code · decide between options

```text
/parallax:parallax We have 480 open support tickets, a $12,000 cap and six weeks.
Compare a specialist rotation, short-term contractors and self-service guides.
All options must start within two weeks. Show how the choice changes if protecting
engineering time matters more than preserving the budget. Flag missing estimates.
```

### Codex · forecast a milestone

```text
$parallax:parallax Can we open the community garden by May 30? The site is ready,
one of two hosts is confirmed and the inspection date is pending. Five of eight
similar gardens opened on time. A free backup venue expires May 12. Define how
to resolve the forecast and when we should change our plan.
```

### Claude Code · review a past judgment

```text
/parallax:parallax Review the original May 8 garden forecast in analysis.json.
On May 14 we learned that June 1 was the first inspection slot. The garden opened
June 2. Judge the original decision using only information available on May 8,
then explain what the outcome teaches us. Preserve the original forecast.
```

### Send a dashboard change back to the agent

Change weights or ratings in the dashboard and select **Copy for agent**. Paste the text into the chat. It names the case folder, your changes and their effect. The agent checks each change and tells you if the conclusion should move.

## Read and revise an analysis

The agent creates a case directory such as `analyses/checkout/` with three files.

| File | Use |
| --- | --- |
| `dashboard.html` | Open locally. Inspect sources, change weights or ratings, remove evidence and compare the result with the original judgment. |
| `brief.md` | Read the conclusion, uncertainty, competing accounts and next checks. |
| `analysis.json` | Edit the underlying case or pass it back to the agent for a revision. |

Decision scores reflect weighted preferences on a 0–100 scale. In the other modes, fewer conflict points mean fewer weighted contradictions. The report names the weaker explanations and marks those the evidence rules out. Ranges show how unknown inputs could affect the comparison. **These scores do not measure probability.** The agent states its judged likelihood for each explanation separately, as a percent range.

**Save scenario** downloads the original case with your chosen weights and ratings. Reopen it with the renderer or ask the agent to reassess the conclusion. The HTML embeds the entire case, including filtered rows and source details. Review it before sharing.

## Try the renderer without an agent

Run this from the repository root to generate the fictional support example.

```sh
skill=plugins/parallax/skills/parallax
python3 "$skill/scripts/render.py" "$skill/references/example.json" --output-dir demo
```

Open `demo/dashboard.html` in your browser. For a diagnosis, use `references/example-diagnose.json` and a different output directory. To test a change without opening the dashboard, run with `--check --try "2=0"`, which removes row 2. To try a saved scenario, replace the JSON input with your downloaded file and choose a fresh output directory. Use `--check` to validate and preview scores without writing files. Use `--replace` only when you intend to overwrite generated reports.

The [analysis playbook](plugins/parallax/skills/parallax/references/playbook.md) adapts methods from Richards J. Heuer, Jr.’s *Psychology of Intelligence Analysis*. The [case format](plugins/parallax/skills/parallax/references/format.md) documents Parallax’s scoring rules, inputs and uncertainty bounds.

## GitHub Pages

Open [docs/index.html](docs/index.html) in a browser for a local preview. The site includes the fictional example and works without a build step.

GitHub Pages publishes [the live site](https://esshka.github.io/parallax/) from `/docs` on `main`. On a standard GitHub project URL, the site derives the marketplace address from the owner and repository name. Local previews and custom domains show checkout-based commands.

To refresh the public demo after changing the renderer, run the following from the repository root. Use only fictional data in `docs/`.

```sh
skill=plugins/parallax/skills/parallax
cp "$skill/references/example.json" docs/demo/analysis.json
cp "$skill/references/example-diagnose.json" docs/demo/diagnose/analysis.json
python3 "$skill/scripts/render.py" docs/demo/analysis.json --replace
python3 "$skill/scripts/render.py" docs/demo/diagnose/analysis.json --replace
```

Run the renderer tests with `python3 -B -m unittest discover -s tests`.

If you change the ratings or weights in either sample, update the matching example in [docs/site.js](docs/site.js).
