# MCQ Quiz Template

Reusable single-file MCQ practice platform. Drop this folder into any subject directory, fill in the questions, and open the HTML.

## What it does

- Quiz per topic OR mix all topics
- Wrong-answer re-queueing (one correct = mastered) — Quizlet-style learn mode
- Break prompt every 7 questions ("continue or stop?")
- Green flash + ✓ Correct on right answers; red flash + rationale on wrong
- Progress bar + live streak counter
- 3 medals stored per topic in `localStorage`:
  - 🥉 **Topic finished** — first full master of all questions
  - 🥈 **3× completed** — finished the topic three times
  - 🥇 **Perfect run** — full session with zero wrong answers (stacks)
- Mobile-friendly responsive layout

## Files

| File | What it does |
|---|---|
| `mcq_trainer.html` | The single-file engine — questions get injected here. Open in any browser. |
| `_build_mcq.py` | Python source where you write the questions. Run it to inject + audit. |
| `README.md` | This file. |

## How to use this template for a new subject

1. **Copy this whole folder** into your new subject's directory and rename it (e.g. `marketing-mcq/`).
2. **Open `_build_mcq.py`** in any text editor.
3. **Change `SUBJECT` and `SUBJECT_ID`** at the top — the ID is the key your progress saves under, so make it unique (e.g. `marketing_analytics`).
4. **Edit the `TOPIC_1`, `TOPIC_2`, … lists** with your own questions following the `Q(stem, options, answer, rationale)` pattern. Add more topic lists as needed and register each in the `DATA["blocks"]` list at the bottom.
5. **Run the build**:
   ```bash
   python3 _build_mcq.py
   ```
   The script will audit option-length parity (flagging any answer that's too long/short vs its distractors) and inject the JSON into `mcq_trainer.html`.
6. **Open `mcq_trainer.html`** in a browser. Done.

No server needed — the HTML is fully self-contained and works offline.

## Question-writing rules

Worth re-reading whenever you start a new batch:

- **Situational / application focus** — not rote definitions
  - Good: *"A manager wants to do X. Which framework would you use?"*
  - Good: *"This case is an example of …"*
  - Avoid: *"What does AMO stand for?"* (pure recall)
- **One best answer** per question
- **Distractors swap close neighbours** — the trap lives in conceptual proximity (Harvard ↔ Michigan, affective ↔ continuance ↔ normative, sorting ↔ incentive effect)
- **All four options ≈ same length** — a longer correct option is the #1 way to leak the answer. The build script enforces this within ±10 characters
- **Rationale names the trap** — say which neighbouring concept the distractor borrowed from

## Sharing

To share online via GitHub Pages:
1. Push the folder to a public GitHub repo
2. Repo Settings → Pages → Source: Deploy from a branch → Branch: `main`, folder: `/`
3. Wait ~1 min, then visit `https://<your-user>.github.io/<repo-name>/mcq_trainer.html`

For private use, just open the HTML locally — no GitHub needed.
