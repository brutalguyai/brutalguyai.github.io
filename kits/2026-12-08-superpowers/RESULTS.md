# RESULTS: obra/superpowers (tested Dec 7 2026, for Dec 8)
Repo: https://github.com/obra/superpowers (334,068 stars; #11 on GitHub Trending this week, +5,642 stars this week, captured Dec 7). Skills as in the repo's default branch on Dec 7 (superpowers.tgz).
What it is: a set of agent skills plus a session-start instruction that make a coding agent follow a process: brainstorm, write a spec and plan, true red/green TDD, then execute. For developers using Claude Code, Codex, Cursor and others.
README claims tested: "it *doesn't* just jump into trying to write code. Instead, it steps back and asks you what you're really trying to do"; "It emphasizes true red/green TDD". Not tested: "work autonomously for a couple hours" (subagents not emulated).

## Test
- Mini project (task.txt): expense splitter for 4 flatmates, INR with paise, equal or weighted shares (rent by room size), balances summing to 0, settle-up with the fewest transfers, JSON storage, CLI, fixed function names.
- sp_harness.py: Claude Sonnet 5.5 via the API, resumable agent loop on the laptop shell with bash / write_file / read_file. "sp" mode adds the SessionStart context (using-superpowers SKILL.md, exactly as hooks/session-start injects it) and a Skill tool listing all 15 skills. No subagent tool in either mode. Scripted user: the same 3 fixed replies in both modes. Cap 570K tokens per run (input + cache + output).
- 3 runs each. Scored with my hidden tests (hidden/hidden_test.py, 10 checks, never shown to the agent).
- First attempt (Dec 7 morning) discarded: pytest was missing on the laptop and git could not lock files in the synced folder (in _to_delete/work_try1). Reran all 6 in ~/sp_runs, copied to work/.

## Numbers
| | plain 1 | plain 2 | plain 3 | sp 1 | sp 2 | sp 3 |
|---|---|---|---|---|---|---|
| Asked me before writing code | no | no | no | yes | yes | yes |
| Failing test run before the implementation (red first) | no | no | no | yes | yes | yes |
| Skills loaded | - | - | - | brainstorming, TDD, verification | brainstorming, writing-plans, executing-plans, TDD | same as sp 2 |
| Hidden tests | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 |
| Own tests at the end | 19 pass | 16 pass | 16 pass | 36 pass | 76 pass, 2 fail | 36 pass |
| Finished (said done) | yes | yes | yes | yes | no, hit 570K cap | no, hit 570K cap |
| Tokens (in+cache+out) | 95,989 | 91,862 | 118,224 | 421,331 | 570,819 | 587,760 |
| Model time (s) | 69 | 67 | 74 | 112 | 158 | 138 |
Avg tokens: plain 102,025 vs superpowers 526,637 (5.2x). Most of the extra is cache reads of the growing context (313K-526K per sp run).

## Verdict: LEGIT* (in my test)
The process is real: it asked first 3/3 and wrote a failing test first 3/3 (plain 0/3 and 0/3). Catches: on this job the app was no better (10/10 hidden tests either way), it used ~5x the tokens, and 2 of 3 runs were still mid-plan when they hit 570K tokens.
