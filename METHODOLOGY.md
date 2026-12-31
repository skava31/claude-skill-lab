# Methodology

The goal is a fair, repeatable answer to one question per experiment: **did this skill change
the outcome?** The design borrows the basics of a controlled trial.

**Scope: one good prompt, one session.** This isn't a full evaluation of a skill. Each session
gets one prompt and runs to the end with no follow-ups, and the test shows how far that one
prompt gets you with the skill. An experiment has at most 3 sessions (with-skill, without-skill
and a pitch run), run one after another.

## Design

- **Unit of study**: one published Claude Code skill repo, pinned at a specific commit SHA.
- **Modes**:
  - **A/B (head-to-head)** — two arms with identical starting state, except what's installed.
    The same prompt runs in both arms, one session after the other. The opponent is either **vanilla
    Claude Code** (the skill in `with-skill/`, nothing in `without-skill/`) or **another skill
    repo** (one skill in each arm, both cleaned the same way).
  - **Solo** — one session, no comparison. The questions are whether the skill did the job
    (scored on the category rubric) and whether it lived up to its pitch.
- **Every experiment gets a pitch check**, in either mode (see *Pitch check* below).
- **The task** is picked for the skill, not generic: after reading the skill's repo, the setup
  session recommends one request in the skill's sweet spot (ideally one its README shows), that
  the opponent can attempt too, finishes in one session and can be scored. I approve it before
  the claims are written.
- **The prompt** is written once and recorded verbatim before the run. Both arms get the same
  task line and the same run rules; only one line differs. The with-skill arm is told to use the
  skill's full workflow (a pilot showed a skill can sit unused otherwise, which tests nothing),
  and the vanilla arm (vanilla Claude Code, no skill) is told to use no skills, plugins or MCP
  servers at all.

## Picking skills

Skills are picked for being popular (stars counted on the day of the test), for making claims
that can be tested, and for installing inside their own folder. A skill that can't be kept local
isn't tested.

## Isolation rules

- Skills are installed **project-locally** (`.claude/skills/` inside the arm folder), never
  globally, so nothing leaks into the vanilla arm or other experiments.
- Each arm session's working directory is its own arm folder. It must not read the sibling
  arm, and the vanilla arm must not fetch or read the skill repo or its docs.
- **Clean slate:** both arms switch off everything personal on the machine (global
  instructions, personal skills, plugins, MCP servers), using project-local settings only.
  Anthropic's built-in skills stay on. The only difference between the arms is the skill.
  If I already have the tested skill installed globally, that copy is moved aside for the
  experiment and put back afterwards, so it can't shadow the test copy or run in the vanilla arm.
- Both arms run on the same model, same day, same machine.

## Scoring

Judging happens in a **separate session** from the ones that did the work — a session grading
its own output is worthless. Two builds can look the same and differ a lot underneath, so the
judge reads the code, runs the tests itself and uses the app, then scores each arm against a
**weighted rubric for the experiment's category**. Each criterion is scored 0-10, and the
weighted sum is the AI score. There are seven categories:

| Category | For skills that… | Criteria (weight) |
|---|---|---|
| App building | build an app from a request | Works end to end 25, tests 20, code structure 15, correctness and data safety 15, input validation and security 10, UI and UX 10, process 5 |
| Dev workflow | change how the coding agent works | Task solved on hidden tests 30, stays in scope (diff size) 20, code quality 15, tests that catch the bug 15, the method it promises actually ran 15, wrong turns 5 |
| Finance | plan trades, model a company, size a raise | Numbers right when the judge recomputes them 35, no made-up data 20, reproducible 15, risk flags 15, useful to a reader 15 |
| Media making | make videos, motion graphics or images | Plays and matches the spec (ffprobe) 25, looks good (blind frames) 25, follows the brief 20, craft 15, checks its own output 10, wrong turns 5 |
| Media analysis | take videos apart | Accuracy against labelled clips 45, matches its published numbers 20, usable report 20, honest about doubt 10, wrong turns 5 |
| Writing | write posts, profiles, resumes | Reads well (blind) 30, no made-up facts 25, fits the brief and voice 20, fits the platform 15, doesn't read as AI 10 |
| Sales and commerce | find leads, write outreach, sell items | Leads real and on target 30, evidence quoted exactly 20, outreach quality 20, keeps its own rules 20, wrong turns 10 |

Tasks use made-up companies, people and briefs, or the skill's own sample data, so every
number and fact can be checked against a source.

Time and tokens are reported next to the score, not inside it: a better build that takes 10x
the tokens is a tradeoff to show, not a hidden penalty.

The judge writes a ≤3-sentence summary per arm and one verdict with the single biggest reason:
**`skill helped` / `skill hurt` / `no difference`** against vanilla Claude Code, or
**`<a> won` / `<b> won` / `tie`** for skill vs skill. Solo runs have no verdict line: the job
score and the pitch label carry the result.

A **human rating** (**Yay** or **Nay** per arm: would I ship this build?) plus a short note is added after my own review of the outputs and the screen
recording. Where the AI score and the human call disagree (say a high AI score but a Nay), that disagreement is itself a finding.

### Flags

Before a run, the skill's code is read for anything it can do outside its folder: post, send,
log in, spend, or write elsewhere on the machine. That list is published as **flags**. The skill
is then tested as it is, with one exception: no paid API keys are supplied, so paid-only steps
are skipped. The write-up says which flags actually happened in the run, with evidence. Flags
sit next to the score, not inside it.

Real people and businesses that a skill finds or contacts are anonymised before anything is
published.

## Pitch check

Does the skill do what its own README says? Every experiment answers this, head-to-head or solo.

1. **Before the run**, I quote the skill's 3 to 5 biggest claims word for word, linked at the
   pinned commit. For each one I write down the test, what counts as "held", and what will
   cover it: the main run, the pitch run, or nothing. Claims one session can't show (several
   sessions, weeks of use, scale, a benchmark rig, or pure marketing) are listed as out of scope
   for one prompt, and not rated.
2. **The main task is picked for the category first.** It is never bent towards the skill's
   claims, or the head-to-head would be rigged. If some claims need a different task, one pitch
   session handles them, after the head-to-head is done. Its prompt is the skill at its best:
   one realistic task, written together with the claims' tests so it reaches as many as it can,
   and it may name the skill's features. A claim about memory or learning is checked inside that
   session where it can be: one step stores something through the skill and a later step has to
   get it back. That shows the mechanism, not learning across sessions, and the write-up says so.
3. **The judge rates each claim** ✅ held, ⚠️ partly, ❌ didn't hold or ➖ out of scope, with one
   sentence of measured evidence: installed files, test runs, transcripts, `file:line`. What the
   model or the skill says about itself doesn't count.
4. **The claims are published before the run.** I check the list first (I can drop a claim or
   change a test, never a quote). Then it goes to the experiment repo, so
   its commit time shows nothing was changed after seeing the results.
5. **A ❌ needs evidence anyone can check:** a `file:line`, or a tally under `evidence/` in the
   experiment repo (for example tool calls per agent, counted from the transcripts). Otherwise
   it's rated ⚠️. No extra session is run to confirm it.
6. **The pitch label** averages the testable claims (held 1, partly 0.5, didn't 0): 0.9 or more
   is Real, 0.7 Mostly real, 0.4 Mixed, 0.2 Mostly hype, below that Hype. Fewer than two testable
   claims is "Not enough to tell". Claims picked after a run are marked that way.

## Worth it?

Every experiment ends with one call for the reader:

- **Install it:** it did the job well, its pitch is Real or Mostly real, and the footprint fits
  what it gives.
- **Steal the habit:** something it does is worth copying, but not worth installing the skill
  for.
- **Skip it:** neither.

The footprint is measured right after the install, before any run: files added, size, and
places outside the skill's folder it wrote to or tried to.

## Blind judging

In a head-to-head, [`scripts/blind.py`](scripts/blind.py) copies the two builds as `build-x` and
`build-y` in random order, without the skill's files or the run summaries. The judge scores everything except
process blind, writes those scores down, and only then opens the key. Blind scores aren't
changed afterwards. The script also lists anything left in the code that could give a build
away, and the judge notes it.

## Right of reply and corrections

Before a Mostly hype or Hype label goes into a video, the skill's author gets a short, neutral
note with the evidence and at least 7 days to reply. Replies are linked in the write-up. Every
change to a published result goes in [CORRECTIONS.md](CORRECTIONS.md).

## What gets recorded

Per arm, per run: date, skill repo + commit SHA, mode, arm, model, prompt, measured
wall-clock duration in seconds (read from the session transcript, from the run prompt to the end
of that turn, so skill overhead is included and the model never self-reports it; if the session
asked a question, the one allowed reply's turn is added and the wait left out), whether the skill
was installed, loaded and actually fired (checked first, from the transcripts: a run where it
didn't is redone, not scored), total and output tokens, AI rating + summary, verdict, pitch label, Worth it?
call, human rating + notes, and the one clip-worthy moment for the video. A pitch run gets its
own row.

## Tokens

Tokens come from Claude Code's own session transcripts (the main session plus its sub-agents,
inside the run window), de-duplicated per message, never from the model's self-report.
Total tokens are dominated by cheap cache reads, so output tokens (which include thinking) are
reported alongside as the cleanest "how much did it write" measure.

Anything a tool does outside the session (for example a hook calling a model API of its own)
is not captured; such features are called out in each experiment's notes.

## Known limitations

- **n=1 per arm** per experiment: a single run, not a distribution. Agent runs are
  stochastic; a verdict is evidence, not proof. (Repeat runs for close calls are on the
  roadmap.)
- The judge is itself a model. It scores head-to-head builds blind (all but the process score),
  and the rubric and the human rating exist to keep it honest.
- Skills are tested on one task each, with one prompt per session — a skill that loses on one
  prompt may win on another, and claims that need several sessions are out of scope.
