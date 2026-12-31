# Roadmap

What this lab is building, roughly in order. Checked items are live.

## Per experiment (every `skill-lab-<skill>` repo)

- [x] "Does it live up to its pitch?" section and `claims.md`
- [ ] Side-by-side GIF or screenshot of the two arms at the top of the README
- [ ] `VERDICT.md`: hypothesis → result → what surprised me
- [ ] "Divergence moment" callout — the exact point where the skill changed the outcome
- [ ] Diff summary between arms (`git diff --no-index`) in the README
- [ ] Linked video segment per experiment

## Hub (this repo)

- [x] Methodology doc with rubric and limitations
- [x] Leaderboard generator (`scripts/build_leaderboard.py`)
- [x] Scoreboard, win meter and quality-vs-tokens chart, generated with the leaderboard
- [x] Pitch checks for every skill: claims data, pitch meter, hype meter and table
- [x] Pitch check for ruflo (claims checked after the run)
- [x] Worth it? call, footprint and stars for every skill
- [x] Blind judging for head-to-head tests ([`scripts/blind.py`](scripts/blind.py))
- [x] Corrections log and right of reply
- [x] ruflo: a proper pitch run, with the claims published first (Mostly real)
- [ ] First skill vs skill head-to-head
- [ ] First solo pitch check with claims written down before the run
- [ ] GitHub Action that rebuilds the leaderboard on push
- [ ] Ratings chart: helped/hurt/no-difference over time, AI score vs human Yay/Nay
- [ ] `INSIGHTS.md` with cross-experiment patterns (updated as patterns emerge)
- [ ] GitHub Pages leaderboard site (once 5+ experiments are in)
- [ ] A release tag per published experiment, so the cadence is visible
- [ ] Repeat runs for close verdicts (addresses the n=1 limitation)

## Video (a "Hype vs Reality" series)

- [ ] Video playbook: the story beats (the hype, the setup, the race, the reveal, claim by
      claim, Worth it?), a shot list for each phase, a long YouTube cut and short vertical cuts,
      captions, and the thumbnail and title pattern
- [ ] Video visuals: a claim card for each claim (the quote plus a verdict stamp), and vertical
      9:16 versions of the scoreboard and verdict
- [ ] Brand: the series name, tagline and look, carried into this README and every experiment
      repo
- [ ] Links between videos and repos: a "Watch the video" line at the top of each experiment
      README, a channel link here, and a link back to the repo in each video's description
- [ ] ruflo: optionally send its author a note before the ruflo video goes out, and link any
      reply (not required now: the pitch label is Mostly real, not Mostly hype)

## Profile

- [ ] Pin this repo + profile README positioning the lab
