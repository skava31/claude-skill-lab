# Claude Skill Lab

**I test popular Claude Code skills against vanilla Claude Code to see whether they actually
make the agent better.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/scoreboard-dark.svg">
  <img alt="Scoreboard: skills tested, how often the skill beat vanilla Claude Code, typical token use, and a win meter of helped, no difference and hurt" src="images/scoreboard-light.svg" width="680">
</picture>

## What I've found so far

**One skill in: it built sturdier code, at more than twice the tokens.**

- For each skill, two Claude Code sessions get the same request. One has the skill installed,
  and the other is vanilla Claude Code.
- A third session that built neither scores both out of 10, runs their tests and throws bad
  input at them. Then I look at both myself and say whether I'd ship each one.
- The chart below fills in as I test more skills: each dot is one skill.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/quality-tokens-dark.svg">
  <img alt="Chart of judge score change against token use, one dot per skill, with four zones: better and leaner, better but pricier, worse and leaner, worse and pricier" src="images/quality-tokens-light.svg" width="680">
</picture>

## Every skill tested

**Newest first. Each name links to the full write-up, with screenshots and code.**

<!-- LEADERBOARD:START -->

| Skill | What it is | Verdict | Judge score vs vanilla | Tokens vs vanilla | Biggest finding |
|---|---|---|---|---|---|
| [ruflo](https://github.com/skava31/skill-lab-ruflo) | Multi-agent harness<br><sub>app building</sub> | ✅ Helped<br><sub>my call: Yay / Yay</sub> | +1.1 | 2.3x | Sturdier app with 3.5x the tests, but fewer features |

<!-- LEADERBOARD:END -->

- "Judge score vs vanilla" is the skill's score out of 10 minus vanilla Claude Code's.
- "My call" is whether I'd ship each build: skill first, then vanilla.
- Scores from different categories use different rubrics, so compare them within a category.

## What keeps coming up

**The habits worth copying from each skill, without installing it.**

- Write the API spec first, then hand it to a separate tester agent (from
  [ruflo](https://github.com/skava31/skill-lab-ruflo)). That one habit caught the bugs.
- Heavy harnesses aren't worth it for small builds: ruflo added about 260 files, changed
  global settings and used more than twice the tokens.
- Patterns that hold across several skills go in [INSIGHTS.md](INSIGHTS.md).

## How each test works

**Same request, same model, two clean folders, and a judge that built neither app.**

<details>
<summary>Show the steps</summary>

```mermaid
flowchart LR
  A[Pick a skill and<br/>pin its version] --> B[Session with<br/>the skill]
  A --> C[Vanilla Claude Code<br/>session]
  B --> D[Judge session:<br/>scores, runs tests,<br/>sends bad input]
  C --> D
  D --> E[I review both<br/>and rate them]
  E --> F[Write-up repo<br/>for the skill]
```

- The skill is installed only inside its own test folder. Nothing global on my machine
  changes, and neither session can see the other.
- Both folders start clean: my personal settings, skills and plugins are switched off, so the
  skill is the only difference.
- The judge scores each build against a rubric for that kind of task. For app builds that's:
  does it work, code structure, data safety, input checks, tests, UI and process.
- Time and tokens come from the session logs, never from what the model says about itself.
- Every step and rule is in [METHODOLOGY.md](METHODOLOGY.md). What's next is in
  [ROADMAP.md](ROADMAP.md).

</details>

## Limits

**Each result is a single run, so read it as one data point.**

- One run per side. A close result could flip on a rerun.
- The judge is a model, and it can see which build had the skill.
- I'm one reviewer, with my own taste in what's worth shipping.

## License

**My code and write-ups are [MIT](LICENSE). The skills belong to their authors.**

- Each write-up links to the skill at the exact version tested. Their code is never copied
  here.
