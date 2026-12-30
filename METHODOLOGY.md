# Methodology

The goal is a fair, repeatable answer to one question per experiment: **did this skill change
the outcome?** The design borrows the basics of a controlled trial.

## Design

- **Unit of study**: one published Claude Code skill repo, pinned at a specific commit SHA.
- **Modes**:
  - **A/B** — two arms with identical starting state. The skill is installed project-locally
    in the `with-skill/` arm only. The same prompt runs in both arms in parallel sessions.
  - **Solo** — no vanilla arm; used when the skill's value is absolute rather than comparative
    (e.g. "can it do the thing at all").
- **The prompt** is written once and recorded verbatim before the run. Both arms get the same
  task line and the same run rules; only one line differs. The with-skill arm is told to use the
  skill's full workflow (a pilot showed a skill can sit unused otherwise, which tests nothing),
  and the vanilla arm (vanilla Claude Code, no skill) is told to use no skills, plugins or MCP
  servers at all.

## Isolation rules

- Skills are installed **project-locally** (`.claude/skills/` inside the arm folder), never
  globally, so nothing leaks into the vanilla arm or other experiments.
- Each arm session's working directory is its own arm folder. It must not read the sibling
  arm, and the vanilla arm must not fetch or read the skill repo or its docs.
- **Clean slate:** both arms switch off everything personal on the machine (global
  instructions, personal skills, plugins, MCP servers), using project-local settings only.
  Anthropic's built-in skills stay on. The only difference between the arms is the skill.
- Both arms run on the same model, same day, same machine.

## Scoring

Judging happens in a **separate session** from the ones that did the work — a session grading
its own output is worthless. Two builds can look the same and differ a lot underneath, so the
judge reads the code, runs the tests itself and uses the app, then scores each arm against a
**weighted rubric for the experiment's category**. For app-building:

| Criterion | Weight |
|---|---|
| Works end to end | 25% |
| Code structure | 15% |
| Correctness and data safety | 15% |
| Input validation and security | 10% |
| Tests (exist, pass, cover failure paths) | 20% |
| UI and UX | 10% |
| Process | 5% |

Time and tokens are reported next to the score, not inside it: a better build that takes 10x
the tokens is a tradeoff to show, not a hidden penalty.

The judge writes a ≤3-sentence summary per arm and one verdict with the single biggest reason:
**`skill helped` / `skill hurt` / `no difference`**.

A **human rating** (**Yay** or **Nay** per arm: would I ship this build?) plus a short note is added after my own review of the outputs and the screen
recording. Where the AI score and the human call disagree (say a high AI score but a Nay), that disagreement is itself a finding.

## What gets recorded

Per arm, per run: date, skill repo + commit SHA, mode, arm, model, prompt, measured
wall-clock duration in seconds (read from the session transcript, from the run prompt to the end
of that turn, so skill overhead is included and the model never self-reports it), whether the skill
actually fired, total and output tokens, AI rating + summary, verdict, human rating +
notes, and the one clip-worthy moment for the video.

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
- The judge is itself a model and sees which arm is which; the rubric and the human rating
  exist to keep it honest.
- Skills are tested on one task each — a skill that loses on one prompt may win on another.
