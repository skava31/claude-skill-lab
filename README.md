# Claude Skill Lab

**I test popular Claude Code skills to see whether they actually make the agent better.**

- There are plenty of "awesome skills" lists, and almost no measurements. I wanted numbers.
- For each skill, two Claude Code sessions get the same request. One has the skill installed,
  and the other is plain Claude Code.
- A third session that built neither judges both. Then I look at them myself and say whether
  I'd ship each one.

## Results so far

**One skill tested: ruflo helped, but not the way I expected.**

<!-- LEADERBOARD:START -->
### App building

| Skill | Tested | Verdict | Judge's score (skill / plain) | My rating (skill / plain) | Time (skill / plain) | Tokens (skill / plain) | Write-up |
|---|---|---|---|---|---|---|---|
| ruflo | 2026-12-30 | skill helped | 8.1 / 7.0 | Yay / Yay | 6m42s / 5m38s (1.2x slower) | 2.8M / 1.2M | [Read it](https://github.com/skava31/skill-lab-ruflo) |
<!-- LEADERBOARD:END -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/skava31/skill-lab-ruflo/main/images/scores-dark.svg">
  <img alt="Radar chart of judge scores out of 10, ruflo vs plain Claude Code: works end to end 8 vs 6.5, code structure 8 vs 7.5, data safety 7.5 vs 8, validation and security 9 vs 6, tests 9 vs 6, UI 7 vs 8.5, process 8 vs 8" src="https://raw.githubusercontent.com/skava31/skill-lab-ruflo/main/images/scores-light.svg" width="520">
</picture>

- Ruflo built the sturdier app: it survived every bad request I sent, and the plain build
  crashed on one malformed URL.
- Plain Claude Code built the nicer app, with more features and a better UI, using less than half the
  tokens.
- The full story, with screenshots and code: [skill-lab-ruflo](https://github.com/skava31/skill-lab-ruflo).
- Next skills to test are in [ROADMAP.md](ROADMAP.md).

## How each test works

**Same request, same model, two clean folders, and a judge that built neither app.**

```mermaid
flowchart LR
  A[Pick a skill and<br/>pin its version] --> B[Session with<br/>the skill]
  A --> C[Plain Claude Code<br/>session]
  B --> D[Judge session:<br/>scores, runs tests,<br/>sends bad input]
  C --> D
  D --> E[I review both<br/>and rate them]
  E --> F[Write-up repo<br/>for the skill]
```

- The skill is installed only inside its own test folder. Nothing global on my machine
  changes, and neither session can see the other.
- Both folders start clean: my personal settings, skills and plugins are switched off, so the
  skill is the only difference.
- The judge scores each build out of 10 against a rubric for that kind of task. For app builds
  that's: does it work, code structure, data safety, input checks, tests, UI and process.
- Time and tokens come from the session logs, never from what the model says about itself.
- Every step and rule is in [METHODOLOGY.md](METHODOLOGY.md).

## What I'm learning

**Every test ends with habits worth copying and ones to skip.**

- From ruflo, worth copying: write the API spec first, then hand it to a separate tester agent.
  That one habit caught the bugs.
- From ruflo, worth skipping: a heavy harness for a small build. It added about 260 files,
  changed global settings and used twice the tokens.
- Patterns across skills will go in [INSIGHTS.md](INSIGHTS.md) once there's more than one
  result to compare.

## Limits

**Each result is a single run, so read it as one data point.**

- One run per side. A close result could flip on a rerun.
- The judge is a model, and it can see which build had the skill.
- I'm one reviewer, with my own taste in what's worth shipping.

## License

**My code and write-ups are [MIT](LICENSE). The skills belong to their authors.**

- Each write-up links to the skill at the exact version tested. Their code is never copied
  here.
