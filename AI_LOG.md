# AI usage log

**AI used:** Claude Opus 5.5 (claude.ai).



**AI made:** the code, tests and scripts; the 100 practice stories with draft labels;

**I did:**
- Came up with the project idea, based on the anti-bullying app I am building.
- Designed how the tool works in my proposal: three outcomes (no flags, review, priority), a person always makes the final decision, and crisis results reported separately because missing a crisis story is the worst mistake.
- Chose the data sources (Jigsaw, cyberbullying tweets, and practice stories) and the tools (regex rules, Detoxify, SQLite for the review step).
- Set up the Python environment on my laptop and installed the project.
- Ran all 35 tests and the rules-only evaluation on the 100 stories.
- Installed and ran Detoxify myself, and ran the per-type breakdown for both versions to compare them.
- Decided to keep the Claude scorer as a next step instead of testing it now.
- Modified the harmful-word list in rules.py after reviewing the errors, and re-ran the tests and evaluations.


**Corrected or rejected:**
- Testing found a bug in the data sampling code, which was fixed.
- An "explicit vs. indirect" crisis split was removed because it was circular.


**How I checked it:** I ran all 35 tests on my laptop (all pass), ran the evaluation on the 100 stories with rules only and with Detoxify, and ran the per-type breakdown. My results matched the report exactly.