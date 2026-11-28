# Productivity pilot (objective 7): with the assistant vs GitHub search only

**What this is:** a small timed **pilot** run by the author (n = 1). It is not a user study. Report it as a pilot with its limits: one participant who already knows the repository a little, 6 tasks, and self-timing.

**Repository:** `Rmehta26/AI-Email-Automation-System`. Reference answers: `evaluation/questions_v2_review.md`. **Don't look at them until you have answered.**

## How to run it (about 20 minutes)
1. **Tasks marked Tool:** use the dashboard at `http://127.0.0.1:8000/app` (Gemini model). You may open the cited evidence links.
2. **Tasks marked Manual:** use only github.com (code search, file browsing, commits). No AI tools.
3. **Timing:** start a stopwatch when you read the task and stop it when you have written your answer.
4. **Check:** compare your answer with the reference and mark it correct (Y), partly correct (P) or wrong (N).

| # | Task (from the verified set) | Method | Minutes | Correct (Y/P/N) |
|---|---|---|---:|---|
| 1 | C06: How does `/predict` decide whether an email is spam, and what confidence does it return? | Tool | | |
| 2 | C18: What columns does the `emails` table have? | Manual | | |
| 3 | C23: How does the processor choose between real IMAP email and mock mode? | Tool | | |
| 4 | C12: How does `/extract-actions` find action items without Gemini? | Manual | | |
| 5 | B02: What happens to an email's status if PATCH sends only a reply? Why? | Tool | | |
| 6 | H04: What did the most recent commit change, and why? | Manual | | |

## Results (fill in after the run)
- **With the tool:** mean ___ min per task, ___ of 3 correct.
- **Manual:** mean ___ min per task, ___ of 3 correct.
- **Limits:** n = 1; the tasks differ; the author helped build both the repository and the questions; self-timed.
