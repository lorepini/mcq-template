#!/usr/bin/env python3
"""Build the MCQ data and inject it into mcq_trainer.html.

═══════════════════════════════════════════════════════════════════════════════
  HOW TO USE THIS TEMPLATE
═══════════════════════════════════════════════════════════════════════════════

1. Change SUBJECT and SUBJECT_ID below.
2. Edit the TOPIC_1, TOPIC_2 … lists with your own Q(...) calls.
3. Add or remove topics — the engine reads however many BLOCKS you define.
4. Run:    python3 _build_mcq.py
   - Audits option-length parity (no answer should be ±10 chars off from its
     longest/shortest distractor — otherwise the option length leaks the answer)
   - Injects the JSON into mcq_trainer.html in place
5. Open mcq_trainer.html in any browser.

═══════════════════════════════════════════════════════════════════════════════
  QUESTION-WRITING RULES (from study_sheets_recipe v1)
═══════════════════════════════════════════════════════════════════════════════

  ✓ SITUATIONAL / APPLICATION focus — not rote definitions.
       Good stems:
         "A manager wants to do X. Which framework would you use?"
         "This case is an example of …"
         "Author Y argues that …"
         "The diagnosis is …"
       Avoid: "Which set is the four C's?" (pure recall)

  ✓ ONE BEST ANSWER per question.

  ✓ DISTRACTORS swap CLOSE neighbours — that's where confusion lives:
         Harvard ↔ Michigan ↔ AMO (HRM models)
         Affective ↔ Continuance ↔ Normative (commitment)
         Sorting effect ↔ Incentive effect (Gerhart & Rynes)
         Forced distribution ↔ BARS ↔ MBO (PM methods)
       Author swaps also work: Beck ↔ Giddens, Pfeffer ↔ Freeman, etc.

  ✓ ALL FOUR OPTIONS ≈ SAME LENGTH.
       Longer correct option = #1 leak; the audit will flag this.

  ✓ RATIONALE names the trap (which neighbour the distractor borrowed from).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "mcq_trainer.html"

LENGTH_TOLERANCE = 10  # max char gap between correct option and longest/shortest distractor

# ─── Edit these ───────────────────────────────────────────────────────────
SUBJECT = "Sample Subject"          # shown on the home screen
SUBJECT_ID = "sample_subject"        # used as localStorage key — make it unique
# ──────────────────────────────────────────────────────────────────────────


def Q(stem, options, answer, rationale):
    """One MCQ: stem, list of 4 options, index of correct (0-3), one-line rationale."""
    return {"q": stem, "options": options, "answer": answer, "rationale": rationale}


# ═══════════════════════════════════════════════════════════════════════════
# TOPIC 1 — Rename the title and replace these example questions
# ═══════════════════════════════════════════════════════════════════════════
TOPIC_1 = [

    # Example 1: "Which framework would you use if…" style
    Q("A team manager wants to redesign a boring role to lift motivation. The framework she should reach for is:",
      ["Job Characteristics Model", "Three-Component Commitment", "Self-Determination Theory", "Conservation of Resources"], 0,
      "JCM (Hackman & Oldham) — five core characteristics drive motivation. The others target different constructs."),

    # Example 2: "This case is an example of…" style
    Q("A new employee is paired with one assigned mentor for six months. The onboarding strategy used is:",
      ["Sequential socialization", "Individual socialization", "Collective socialization", "Anticipatory socialization"], 1,
      "Individual = 1-on-1 mentorship. Sequential = predetermined stages; collective = group cohort training."),

    # Example 3: "Author X argues that…" style
    Q("A consultant argues that unions and high-commitment work systems reinforce each other. This view is most associated with:",
      ["Pfeffer", "Aguinis", "Hackman & Oldham", "Beer and colleagues"], 0,
      "Pfeffer's argument: unions sustain HPWS by locking in commitments via contract."),

    # Add more questions following the same pattern…
]


# ═══════════════════════════════════════════════════════════════════════════
# TOPIC 2 — Duplicate this block for each topic / module / session you have
# ═══════════════════════════════════════════════════════════════════════════
TOPIC_2 = [

    Q("A firm wants pay to attract and retain risk-tolerant high performers. The mechanism it relies on is:",
      ["The incentive effect", "The sorting effect", "Internal pay equity", "External pay equity"], 1,
      "Sorting effect (Gerhart & Rynes) — pay structure self-selects who joins and stays."),

    Q("A manager rates one employee highly across all dimensions because she admires one strength. This is:",
      ["Halo error", "Leniency error", "Recency bias", "Central tendency"], 0,
      "Halo = one trait colors all ratings."),

    Q("A bargaining committee reaches a tentative deal. It takes effect only after:",
      ["The CEO signs the deal", "Mediator approval is given", "Majority member ratification vote", "The business agent signs it"], 2,
      "Ratification by majority vote is required; without it, the deal is dead."),

]


# ═══════════════════════════════════════════════════════════════════════════
# Assemble the DATA dict — add/remove BLOCKS entries to match your topics
# ═══════════════════════════════════════════════════════════════════════════
DATA = {
    "subject": SUBJECT,
    "subjectId": SUBJECT_ID,
    "blocks": [
        {"id": "t1", "title": "Topic 1 — Rename this title",   "questions": TOPIC_1},
        {"id": "t2", "title": "Topic 2 — Rename this title",   "questions": TOPIC_2},
        # {"id": "t3", "title": "Topic 3 — …", "questions": TOPIC_3},
        # …add as many as you need
    ],
}


# ═══════════════════════════════════════════════════════════════════════════
# Audit + inject — you generally don't need to edit below this line
# ═══════════════════════════════════════════════════════════════════════════
def audit(data) -> list[str]:
    """Flag questions whose correct option is suspiciously longer/shorter than its distractors."""
    warnings = []
    total = 0
    for b in data["blocks"]:
        for i, q in enumerate(b["questions"]):
            total += 1
            opts = q["options"]
            assert len(opts) == 4, f"{b['id']}#{i}: must have exactly 4 options"
            assert 0 <= q["answer"] < 4, f"{b['id']}#{i}: bad answer index"
            correct_len = len(opts[q["answer"]])
            distractor_lens = [len(o) for j, o in enumerate(opts) if j != q["answer"]]
            longest = max(distractor_lens)
            shortest = min(distractor_lens)
            if correct_len - longest > LENGTH_TOLERANCE:
                warnings.append(
                    f"  ⚠ {b['id']} Q{i+1}: correct {correct_len} chars, longest distractor {longest} "
                    f"({correct_len - longest} over) — '{q['q'][:60]}…'"
                )
            elif correct_len < shortest - LENGTH_TOLERANCE:
                warnings.append(
                    f"  ⚠ {b['id']} Q{i+1}: correct {correct_len} chars, shortest distractor {shortest} "
                    f"({shortest - correct_len} under) — '{q['q'][:60]}…'"
                )
    print(f"Audited {total} questions across {len(data['blocks'])} topics.")
    return warnings


def inject(html_path: Path, data: dict) -> None:
    html = html_path.read_text(encoding="utf-8")
    new_json = json.dumps(data, indent=2, ensure_ascii=False)
    pat = re.compile(
        r'(<script id="quiz-data" type="application/json">)(.*?)(</script>)',
        re.DOTALL,
    )
    if not pat.search(html):
        sys.exit('ERROR: <script id="quiz-data"> block not found in HTML.')
    new_html = pat.sub(
        lambda m: m.group(1) + "\n" + new_json + "\n" + m.group(3),
        html,
        count=1,
    )
    html_path.write_text(new_html, encoding="utf-8")
    print(f"Injected {sum(len(b['questions']) for b in data['blocks'])} questions into {html_path.name}")


if __name__ == "__main__":
    warns = audit(DATA)
    if warns:
        print(f"\n{len(warns)} length-parity warnings (tolerance: ±{LENGTH_TOLERANCE} chars):")
        for w in warns:
            print(w)
    else:
        print("All options pass length-parity check ✓")
    inject(HTML, DATA)
