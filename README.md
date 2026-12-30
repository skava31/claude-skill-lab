# Claude Skill Lab

**Controlled experiments on published Claude Code skills — does installing a skill actually make the agent better?**

Everyone ships "awesome skills" lists. Almost nobody measures them. This lab runs each popular
skill repo through a controlled comparison: two identical Claude Code sessions, the exact same
prompt, one with the skill installed and one without. An independent judge session scores both
against a fixed rubric, and I add a human rating after reviewing the outputs myself. Every run
is screen-recorded.

## Leaderboard

<!-- LEADERBOARD:START -->
### app-building

| Date | Skill | AI: with / without | Human (Yay/Nay): with / without | Time: with / without | Tokens: with / without | Verdict | Repo |
|---|---|---|---|---|---|---|---|
| 2026-12-30 | **ruflo** | 8.1 / 7.0 | Yay / Yay | 6m42s / 5m38s (1.2x slower) | 2.8M / 1.2M | skill helped | [skill-lab-ruflo](https://github.com/skava31/skill-lab-ruflo) |
<!-- LEADERBOARD:END -->

Regenerated from the lab's results log by [`scripts/build_leaderboard.py`](scripts/build_leaderboard.py).

## How an experiment works

1. **Pin** the skill repo at a specific commit SHA and record the exact test prompt.
2. **Isolate** two arms: `with-skill/` (skill installed project-locally) and `without-skill/`
   (clean control). Neither arm can see the other; the control arm never reads the skill repo.
3. **Run** the identical prompt in both arms in parallel sessions.
4. **Judge** in a separate session — never the one that did the work — scoring each arm with a
   weighted rubric for its category (for app builds: works, structure, data safety, validation,
   tests, UI, process), with a verdict: `skill helped` / `skill hurt` / `no difference`, plus
   learnings: what the skill did that's worth copying and what isn't.
5. **Human rating** (Yay / Nay per arm, plus a note) added after my own review of the outputs — the ground truth column.

Full protocol: [METHODOLOGY.md](METHODOLOGY.md). What's being built next: [ROADMAP.md](ROADMAP.md).

## Experiment repos

Each tested skill gets its own repo — `skill-lab-<skill>` — containing both arms' full output,
the experiment metadata, the judge's verdict, and a side-by-side comparison in its README.
Links appear in the leaderboard as experiments land.

## Insights

Cross-experiment patterns (when skills help, when they hurt, when they never fire) are
collected in [INSIGHTS.md](INSIGHTS.md).

## License

My code and writeups: [MIT](LICENSE). The skills under test belong to their authors and are
referenced by repo URL + commit SHA, never vendored here.
