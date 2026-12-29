# Methodology

The goal is a fair, repeatable answer to one question per experiment: **did this skill change
the outcome?** The design borrows the basics of a controlled trial.

## Design

- **Unit of study**: one published Claude Code skill repo, pinned at a specific commit SHA.
- **Modes**:
  - **A/B** — two arms with identical starting state. The skill is installed project-locally
    in the `with-skill/` arm only. The same prompt runs in both arms in parallel sessions.
  - **Solo** — no control arm; used when the skill's value is absolute rather than comparative
    (e.g. "can it do the thing at all").
- **The prompt** is written once, recorded verbatim before the run, and pasted identically
  into each arm. It describes only the task — it never mentions the experiment, the skill, or
  the arm, so neither session is nudged.

## Isolation rules

- Skills are installed **project-locally** (`.claude/skills/` inside the arm folder), never
  globally, so nothing leaks into the control arm or other experiments.
- Each arm session's working directory is its own arm folder. It must not read the sibling
  arm, and the control arm must not fetch or read the skill repo or its docs.
- Both arms run on the same model, same day, same machine.

## Scoring

Judging happens in a **separate session** from the ones that did the work — a session grading
its own output is worthless. The judge reads both arms' outputs and run summaries, then scores
each arm out of 10, equal weight across:

| Dimension | Question |
|---|---|
| Completion | Did it do what the prompt asked, end to end? |
| Correctness | Does the output actually work / survive a spot check? |
| Quality | Polish, structure, taste beyond the bare minimum |
| Process | Directness: few wrong turns, no flailing, sensible tool use |

The judge writes a ≤3-sentence summary per arm and one verdict with the single biggest reason:
**`skill helped` / `skill hurt` / `no difference`**.

A **human rating** (also /10) is added after my own review of the outputs and the screen
recording. Where the AI and human ratings disagree, that disagreement is itself a finding.

## What gets recorded

Per arm, per run: date, skill repo + commit SHA, mode, arm, model, prompt, approximate
duration, whether the skill actually fired, AI rating + summary, verdict, human rating +
notes, and the one clip-worthy moment for the video.

## Known limitations

- **n=1 per arm** per experiment: a single run, not a distribution. Agent runs are
  stochastic; a verdict is evidence, not proof. (Repeat runs for close calls are on the
  roadmap.)
- The judge is itself a model and sees which arm is which; the rubric and the human rating
  exist to keep it honest.
- Skills are tested on one task each — a skill that loses on one prompt may win on another.
