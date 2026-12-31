# Claude Skill Lab

**I test popular Claude Code skills two ways: head-to-head against vanilla Claude Code or
another skill, and on their own against their pitch.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/scoreboard-dark.svg">
  <img alt="Scoreboard: skills tested, how often the skill beat vanilla Claude Code, how often it lived up to its pitch, how many are worth installing, a win meter of helped, no difference and hurt, and a pitch meter of lived up, mixed and hype" src="images/scoreboard-light.svg" width="680">
</picture>

- **Head-to-head:** two Claude Code sessions get the same request. One has the skill, the other
  is vanilla Claude Code or a different skill. Which build is better?
- **Pitch check:** every skill gets one, head-to-head or not. I quote its biggest claims from
  its README and check each one against what actually happened.
- A separate Claude session that built nothing does the scoring, blind where there are two
  builds. Then I look at the builds myself and make the final call: **install it**, **steal the
  habit**, or **skip it**.

## Head-to-head results

**One skill in: it built sturdier code, at more than twice the tokens.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/quality-tokens-dark.svg">
  <img alt="Chart of judge score change against token use, one dot per skill tested against vanilla Claude Code, with four zones: better and leaner, better but pricier, worse and leaner, worse and pricier" src="images/quality-tokens-light.svg" width="680">
</picture>

<!-- HEAD2HEAD:START -->

| Skill | Against | Verdict | Score | Tokens | My call | Biggest finding |
|---|---|---|:-:|:-:|:-:|---|
| [ruflo](https://github.com/skava31/skill-lab-ruflo) | vanilla | ✅&nbsp;Helped | +1.1 | 2.3x | Yay&nbsp;/&nbsp;Yay | Sturdier app and 3.5x the tests, but fewer features |

<!-- HEAD2HEAD:END -->

- "Score" is the skill's judge score out of 10 minus its opponent's. "Tokens" is how many
  tokens it used compared with its opponent.
- "My call" is whether I'd ship each build: skill first, then its opponent.
- The chart only shows tests against vanilla Claude Code. Skill vs skill results are in the
  table.

## Pitch checks

**One skill in, and its pitch mostly held: ruflo's swarm memory and vote work when asked for,
but they sit on top of Claude Code's own sub-agents.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/hype-meter-dark.svg">
  <img alt="Hype meter: one bar per skill showing how many of its claims held, partly held, didn't hold or couldn't be tested" src="images/hype-meter-light.svg" width="680">
</picture>

<!-- PITCH:START -->

| Skill | Score | Claims held | Pitch | Worth it? | Footprint | Biggest finding |
|---|:-:|:-:|---|---|---|---|
| [ruflo](https://github.com/skava31/skill-lab-ruflo)&nbsp;<sub>85.6k&nbsp;⭐</sub> | 8.1 | 2&nbsp;of&nbsp;4 | Mostly&nbsp;real | 💡 Steal the habit | 262 files,<br>6 global writes | Its swarm memory and vote work when asked for, but wrap Claude Code's own sub-agents |

<!-- PITCH:END -->

- "Score" is the judge's score out of 10 for what the skill built. The ⭐ count next to each
  skill is its GitHub stars on the day of the test.
- "Claims held" counts the claims I could test that fully held. The hype meter above shows the
  rest: partly held, didn't hold, or out of scope for one prompt.
- The pitch label goes from Real to Hype, based on the claims I could test. Claims one session
  can't show are marked out of scope and don't count.
- "Worth it?" is the bottom line. "Footprint" is the files the install added and the places
  outside its folder it wrote to.

## What keeps coming up

**The habits worth copying from each skill, without installing it.**

- Write the API spec first, then hand it to a separate tester agent (from
  [ruflo](https://github.com/skava31/skill-lab-ruflo)). That one habit caught the bugs, and
  Claude Code's own sub-agents can do it.
- Heavy harnesses aren't worth it for small builds: ruflo added about 260 files, changed
  global settings and used more than twice the tokens.
- Patterns that hold across several skills go in [INSIGHTS.md](INSIGHTS.md).

## How each test works

**One good prompt per session, claims written down first, clean folders, and a judge that built nothing.**

<details>
<summary>Show the steps</summary>

```mermaid
flowchart LR
  A[Pick a skill, pin its version,<br/>pick a task it's built for,<br/>quote its claims] --> B[Session with<br/>the skill]
  A -. head-to-head only .-> C[Opponent session:<br/>vanilla or another skill]
  A -. if a claim needs it .-> P[Pitch session:<br/>one prompt aimed<br/>at its claims]
  B --> D[Judge session:<br/>checks the skill was used,<br/>scores, runs tests,<br/>checks each claim]
  C --> D
  P --> D
  D --> E[I review and<br/>rate the builds]
  E --> F[Write-up repo<br/>for the skill]
```

- Not a full evaluation: each session gets one prompt and runs to the end with no follow-ups.
  The test shows how far one good prompt gets you with the skill.
- Head-to-head tests run two sessions on the same request, one after the other. Solo tests run
  one, with no comparison. Never more than 3 sessions, counting the pitch run.
- The task comes from the skill's own repo: one request its users would actually make, not a
  generic one, that vanilla Claude Code can attempt too. I approve it before anything else.
- Before the run, I quote 3 to 5 claims from the skill's README, write down what would count
  as "held", and publish the list. The commit time shows the goalposts didn't move. If the main
  request can't reach a claim, one pitch session gives the skill one prompt aimed at its claims.
- The skill is installed only inside its own test folder. Nothing global on my machine
  changes, and no session can see another.
- Every folder starts clean: my personal settings, skills and plugins are switched off, so the
  skill is the only difference.
- The judge scores each build against a rubric for that kind of task: app building, dev
  workflow, finance, media making, media analysis, writing, or sales and commerce. Numbers are
  recomputed, facts traced to a source, videos measured, tests rerun. In a
  head-to-head it scores blind first: it gets the two builds as "x" and "y", without the skill's
  files, and only learns which is which before scoring process.
- Anything the skill can do beyond its folder (post, send, log in, spend) is listed as a flag
  before the run, and the write-up says which ones happened. Real people it finds are
  anonymised.
- A claim only gets ❌ if the evidence is in the write-up for anyone to check.
- Time and tokens come from the session logs, never from what the model says about itself.
- Every step and rule is in [METHODOLOGY.md](METHODOLOGY.md). What's next is in
  [ROADMAP.md](ROADMAP.md).

</details>

## Limits

**Each result is a single run, so read it as one data point.**

- One run per side. A close result could flip on a rerun.
- The judge is a model. Blinding hides the skill's files, but the code itself can still give a
  build away. (ruflo was judged before blinding existed.)
- A claim that didn't hold up in my test might hold on a bigger project or a later version.
- I'm one reviewer, with my own taste in what's worth shipping.
- Before a Mostly hype or Hype label goes in a video, I send the skill's author a note and link
  any reply. Every change to a published result is logged in [CORRECTIONS.md](CORRECTIONS.md).

## License

**My code and write-ups are [MIT](LICENSE). The skills belong to their authors.**

- Each write-up links to the skill at the exact version tested. Their code is never copied
  here.
