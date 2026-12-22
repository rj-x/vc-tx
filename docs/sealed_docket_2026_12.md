# December sealed window (2026-12-01 → 14) — spend docket, SIGNED 2026-12-22 (drafted for operator sign-off)

Terms: [GLOSSARY.md](GLOSSARY.md). Policy: [lockbox_policy.md](lockbox_policy.md).
Drafted 2026-11-15 under register 145 (re-entry order item 7).

**GATE, added 2026-12-21 by operator order (register 152, item 6).**
Dec 1–14 stays sealed and unread. Nothing reads it until three things
are done: (1) the sealed-bar fault is closed in every per-bar artifact
and the full campaign re-run (register 151, full scope); (2) the read
package's generator is committed and pinned (`backtest/sealed_read.py`,
register 152); (3) the operator has signed this docket. Signing is
**strike-only: no additions.** Strike an item by wrapping its heading
in `~~…~~`; the generator reads only unstruck headings, refuses an
unsigned docket, and refuses a window not yet in the `SPENT_SEALED`
ledger. Items 1 and 7 were ruled at the sitting of 2026-12-21
(register 152: clause 3 fired; Q1-H11 and Q2-H11 not confirmed) — the
docket's own text says the operator should strike or reword them at
sign-off. This note changes no item.

**Added 2026-12-22 (register 154), before signature:** item 4's
yardstick is now built in the generator — each H1 arm's slice cell
against the 20 B-RANDOM member books (seeds 60–79) under the arm's
identical management on the slice rows; clearance = the cell's median
per trade in ATR units minus the member maximum, with a positive
median. H17–H19 were tagged EXPIRED on 2026-12-22; item 1 reads them.

**SIGNED by the operator on 2026-12-22 (register 155).** Items 1 and 7
struck; the luck budget accepted as printed, as texture. The signature
POST-DATES the window's start: the enumeration below was fixed on
2026-11-15 (register 145), item 8 was added by operator order on
2026-11-27 (register 146), and the window was unread throughout — no
artifact read a Dec 1–14 row before the spend. The sign-off line at the
foot is left as written. The spend is its own ruling of the same day
(register 155): 2026-12 entered `SPENT_SEALED` citing this docket.

**Status at drafting: DRAFT — not signed, nothing spent.** The window is born sealed
(register 30) and stays sealed until a registered ruling spends it. A
window is spent by exactly ONE evaluation; after it the fortnight is
ordinary record and no second sealed-grade read exists (register 138).
Signing this docket does not spend the window — it fixes, before the
first sealed day, what the one evaluation will read and against what.

**Deviation carried from register 138, disclosed:** the policy's spend
clause imagines one pre-registered champion; this docket, like
September's, spends the window on a list of pre-registered questions.
That was the operator's prerogative in September and is again here.

**Fences that bind the whole docket:** rows-confirm (no grade enacts
before operator + reviewer row review); bases-confirm (current-emission
bases, none carried from memory); every number in the read package
computed from stamped artifacts; the slice is open time in
[2026-12-01, 2026-12-15) UTC, ex-lockbox; tape from 2026-12-15 on is
ordinary forward accrual and not part of the graded fortnight.

**A caution specific to this window:** the event clock and the
time-of-day volatility field changed definition on 2026-11-15
(register 140). Items 5 and 8 read fields that moved; their yardsticks
are unchanged but their pre-fix history is not comparable.

## The enumeration

Each item: what is read, the yardstick as its own register entry wrote
it (quoted), and what the item can and cannot do.

### ~~1. The narrative doctrine — clause 3 (registers 69, 110, 138)~~

- **Reads:** the H17 / H18 / H19 composite sentences on the sealed slice
  (journal grades, distinct paths), as in the September package (b1).
- **Yardstick (register 69, consequence 3):** "if sentences also read
  at-floor as their measurements mature, the narrative thesis itself is
  being falsified — and that verdict is accepted on the same terms as
  any atom's."
- **State going in:** September, the named arbiter, read the composites
  deeply negative at scale (net −1097.2 / −3984.2 / −3013.9 on distinct
  n 793 / 572 / 1605; register 138 follow-through). The ruling was laid
  before a sitting that has not been held. **If clause 3 is ruled before
  2026-12-01, this item changes character** — a second arbiter read of a
  ruled question — and the operator should strike or reword it at
  sign-off.

### 2. The scalp arms — second out-of-sample exam (registers 94, 107, 138)

- **Reads:** R-SCALP-H6 and R-SCALP-H6-REF, four legs — eight cells.
- **Yardstick (register 138, docket item):** "the scalp's out-of-sample
  confirmation (register 84/107 machinery — sealed-slice nets vs
  B-RANDOM member bands and the regime-gate floors)."
- **State going in:** September did not confirm — seven of eight cells
  inside their member bands, us30 plain below band minimum.
- **Cannot:** change the recipe. The geometry is fully swept and the
  incumbent stands (registers 100–103, 106).

### 3. R-OP2 × top volatility bucket — third confirmation (register 130)

- **Reads:** R-OP2's top-bucket (atr_pctl ≥ 95) degradation on the
  sealed slice, per leg.
- **Yardstick (register 130, as built):** "a leg clears when the median
  gap exceeds its null p95 with the top bucket measurable. CANDIDATE =
  >= 3 of 4 forward legs clearing."
- **State going in:** cleared 3 of 4 on the honest clock (register 135
  re-read) and 3 of 4 on September's sealed tape.
- **Cannot:** propose a rule. The mechanism slot is empty (the
  operator's pen); a third clear with an empty slot is still a
  candidate and nothing more.

### 4. The H1 harvest arms (register 128)

- **Reads:** R-H1-DELAY3 / DELAY10 / CONFIRM / OWNCURVE / KNIFE, four
  legs — twenty cells.
- **Yardstick (register 128):** "doctrine-axis grading; FORWARD ACCRUAL
  DECIDES" — the doctrine axis being register 62's: initiation lift,
  positive median-per-trade at ≤3×ATR, and clearance beyond the matched
  baseline's FULL member range.
- **State going in:** their first clean weeks (September's sealed
  slice) read broadly negative — DELAY10 negative on all four legs.

### 5. The minimum-volatility gate (register 137)

- **Reads:** the five-point grid (pooled 30/50, tod 30/50, joint 50) on
  the two scalp arms, four legs — forty evidence cells.
- **Yardstick (register 137, as built):** a cell is evidence when its
  net delta "beats [the] band max" of B-RANDOM members replayed "under
  the IDENTICAL gate"; "evidence reads forward/sealed only."
- **State going in:** zero of forty beat their band on September's
  slice. The tod and joint forms read a field whose slots changed at
  register 140 — their December read is the first on native slots.

### 6. The us30 London track crossings (registers 105, 108, 138)

- **Reads:** the us30fut London scalp twins (slot none) — two cells.
- **Yardstick (register 105):** a single-market cell becomes a question
  candidate only via the per-market track — "operator's mechanism
  sentence + selection-aware null + own forward clock at ≥45 rows",
  "graded on consistency statistics only."
- **State going in:** both twins crossed 45 distinct forward rows at
  selection percentiles 96–100, with positive cumulative medians beside
  the package's worst fortnight net — and the mechanism slots are
  EMPTY, so the track graduates nothing whatever December shows.

### ~~7. Q1-H11 and Q2-H11 — only if ungraded on 2026-12-01 (registers 58, 88)~~

- **Q1-H11 yardstick:** "S0-H11's Overlap-session lift (+39.3pp
  conditioned, n=40 backtest, conditioning matrix) PERSISTS in forward
  accrual. GRADING: ≥30 forward Overlap-session fires … INITIATION
  convention; conditioned baseline."
- **Q2-H11 yardstick:** "the ger40fut S0-H11 × R-NEXIT-EARLY × London
  cell RETAINS POSITIVE NET and floor clearance at ≥30 FURTHER forward
  London trades (accrual from mint)."
- **Note:** both clocks passed their bars in September; their row
  packages are prepared (reports/sitting/, register 143). The clean
  path is to grade them at a sitting BEFORE the window and strike this
  item. If they reach December ungraded, the sealed slice is read as a
  consistency check beside the grade, never as the grade's base.

### 8. Q-BEVOL (register 146 — added 2026-11-27 by the operator's order)

- **Reads:** R-BE on nas100fut and us30fut, non-overlap sessions,
  atr_pctl > 95 and atr_pctl_tod > 95 (native slots) — two cells.
- **Yardstick (register 146, fixed before computing):** "(a) per-trade
  median > 0 and win rate above its B-RANDOM members under the
  identical filter and management, and (b) ≥ 70% positive weeks on
  measurable weeks (≥ 3 rows)"; "graded on forward tape from 2026-12-01
  at ≥ 30 qualifying trades per leg."
- **What the window does for it:** Dec 1–14 are the FIRST fourteen days
  of its graded tape, and they are sealed — forward readers skip them
  until the window is spent, so the cell's graded count stays at zero
  through the fortnight and jumps when the spend lands. At the
  discovery tape's rate the fortnight alone cannot reach 30 per leg;
  the docket reads the cell's sealed rows as the first instalment of
  its clock, not as a grade.

## Window-level luck budget (proposed — the draft's one addition)

Register 138's package judged each question against its own member
band; it never stated how many cells the window read in total, or how
many would clear by chance. Proposed, to be printed at the top of the
read package:

| item | cells read | per-cell chance of a clear | expected chance clears |
|---|---|---|---|
| 2 scalp arms vs member band | 8 | ~1 in 21 (beating the best of 20 random books) | ~0.4 |
| 3 R-OP2 legs vs null p95 | 4 legs, one ≥3-of-4 verdict | 5% per leg | 0.2 legs; the 3-of-4 verdict by chance ≈ 0.05% |
| 4 H1 arms vs member range | 20 | ~1 in 21 | ~1.0 |
| 5 min-vol gate vs band max | 40 | ~1 in 21 | ~1.9 |
| 6 us30 London twins | 2 | selection-null percentile, read directly | — |
| 8 Q-BEVOL | 2 legs, clock only | not graded in-window | — |
| **all band/null cells** | **72** | | **~3.5** |

INFERENCE, derivation shown: a random book beats the maximum of a
20-member ensemble about 1 time in 21 (registers 60/61: 20 seeds); legs
and cells are treated as independent, which they are not (twins share
fires; legs share days) — so the true spread is wider than the count
suggests. Reading rule proposed: **up to 3 isolated clears across the
72 cells is what luck alone pays; a result is a finding only where the
clears are concordant (both twins, or ≥3 of 4 legs)** — the standing
rules, restated at window level. Items 1 and 7 are verdict-shaped, not
cell counts, and carry no budget.

## Sign-off

- [x] Items struck / reworded: 1 and 7 struck; none reworded
- [x] Luck budget: accepted as printed, as texture
- [x] Signed (operator), date: 2026-12-22 — recorded as a register entry
  before 2026-12-01; the spend itself is a second, later ruling after
  2026-12-14 (the `SPENT_SEALED` ledger changes only then).
