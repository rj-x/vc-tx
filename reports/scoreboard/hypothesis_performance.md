# Hypothesis Performance — Per-Instrument

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `7cc2a8636` — register 40 fence as amended 2026-08-19 (operator): one section per instrument, each computed only from that instrument's own store and native calendar; uk100 canonical, ger40/nas100/us30 PROVISIONAL (validation pending). Numbers are NEVER pooled across instruments — cross-instrument aggregation is a future registration. This first cross-instrument read is EXPLORATORY: expectations deliberately unregistered; anything interesting becomes a pre-registered question before it becomes a claim.

---

# uk100 (uk100fut) — CANONICAL

Store span (1M, close ts): 2026-07-12 22:06:00+00:00 → 2026-12-24 12:49:00+00:00. Volume type: real futures volume (step-zero audit).

## Summary Matrix (page 1)

Engine `7cc2a8636` — OBSERVATIONAL signal scoreboard - move-detection, not trading; no fills exist here by construction; never validation (docs/hypothesis_lifecycle.md stage 4)

**Review labels are RECOMMENDATIONS — none actioned, review pending operator familiarity.** Cells: marker + precision LIFT vs that context's OWN chance rate, (hits/fires), payoff net/median points (directional rows; either-direction rows have no payoff by construction). ▲/▼ = beyond ±2pp of chance, · = within. (°…) = small-n (fires<20 or episodes<10): dimmed, excluded from any future label arithmetic. Read READING_GUIDE.md first; full detail in hypothesis_performance.json.

| H | label | backtest whole | backtest london | forward whole | forward london |
|---|---|---|---|---|---|
| *context* | | 177 ep; chance 23.8%dir/44.4%either | 53 ep; chance 25.0%dir/47.3%either | 937 ep; chance 24.6%dir/45.3%either | 251 ep; chance 27.3%dir/52.0%either |
| S0-H1 | keep-watching | ▲i+8.2pp (22/69) · p+0.8pp cap38.8 net+194/med+2.8 | ▲i+5.2pp (7/22) · p+11.4pp cap38.5 net+133/med+3.0 | ·i-0.2pp (139/667) · p+1.5pp cap24.5 net+123/med+0.0 | ·i+1.6pp (39/162) · p+1.1pp cap28.2 net-280/med-1.1 |
| S1-H1 | keep-watching | (°▼i-3.7pp (1/5) · p-3.8pp cap59.3 net+9/med+3.0) | — | ▲i+5.0pp (13/50) · p-8.6pp cap22.8 net-18/med-1.4 | (°▲i+16.0pp (5/13) · p-4.2pp cap33.0 net-48/med-13.8) |
| S0-H2 | promote-candidate | ·i-0.6pp (80/347) · p+1.3pp cap34.5 net+781/med+1.5 | ▼i-4.1pp (18/80) · p+7.5pp cap39.6 net+521/med+9.2 | ▼i-3.5pp (554/3162) · p-0.4pp cap26.5 net+2470/med+0.3 | ▼i-6.6pp (107/674) · p+0.1pp cap33.0 net+443/med+0.4 |
| S1-H2 | promote-candidate | ·i-0.3pp (59/252) · p+0.8pp cap34.1 net+540/med+0.9 | ·i+0.5pp (16/59) · p+7.2pp cap38.8 net+559/med+12.0 | ·i-0.9pp (463/2306) · p-0.2pp cap25.0 net+1126/med+0.2 | ▼i-3.5pp (90/474) · p-0.1pp cap32.5 net-274/med-0.3 |
| S0-H3 | keep-watching | — | — | ▲i+5.4pp (19/72) · p+1.8pp cap22.8 net-28/med-0.3 | (°▲i+5.3pp (5/18) · p+6.0pp cap35.1 net-10/med-1.1) |
| S0-H4 | keep-watching | (°▲i+19.2pp (3/7) · p-23.8pp cap— net+14/med+0.5) | (°▼i-26.6pp (0/1) · p-25.0pp cap— net+6/med+5.5) | (°▲i+50.4pp (5/7) · p-10.3pp cap33.5 net+6/med+1.0) | (°▲i+60.8pp (5/6) · p-27.3pp cap— net-2/med+0.0) |
| S0-H5 | keep-watching | — | — | (°▼i-21.0pp (0/2) · p+25.4pp cap24.2 net-8/med-4.2) | (°▼i-22.5pp (0/1) · p+72.7pp cap24.2 net-14/med-13.5) |
| S0-H6 | keep-watching | ·i+1.6pp (9/59) · p+8.0pp cap33.8 [cls 37.8%/13.7%i] net+391/med+5.7 | ·i+0.3pp (4/31) · p+20.4pp cap32.9 [cls 37.7%/12.6%i] net+282/med+16.0 | ▲i+3.0pp (83/604) · p+3.5pp cap25.8 [cls 42.0%/10.7%i] net+350/med+1.9 | ·i+1.6pp (38/303) · p+6.2pp cap26.8 [cls 38.4%/10.9%i] net+752/med+2.8 |
| S0-H7 | keep-watching | ▲i+4.0pp (31/112) · p+8.3pp cap30.3 net+7/med+2.8 | ▲i+2.7pp (12/41) · p+6.7pp cap27.3 net-217/med+2.7 | ▲i+3.3pp (149/613) · p+2.5pp cap24.2 net+278/med+0.7 | ▲i+3.7pp (54/206) · p+3.3pp cap27.5 net+10/med-0.3 |
| S0-H7 (either-dir) | keep-watching | ▼i-4.1pp (43/112) · p+10.1pp cap18.5 | ▼i-5.3pp (17/41) · p+6.4pp cap22.7 | ▼i-3.6pp (216/613) · p+3.2pp cap14.0 | ▼i-4.8pp (77/206) · p+2.4pp cap18.3 |
| S0-H8 | keep-watching | ▼i-3.3pp (136/347) · p+2.3pp cap16.2 | ▼i-15.6pp (25/80) · p+7.7pp cap33.1 | ▼i-5.4pp (1057/3162) · p-1.1pp cap12.5 | ▼i-5.7pp (246/674) · p-1.7pp cap22.0 |
| S0-H9 | keep-watching | ▲i+5.4pp (16/55) · p+5.3pp cap31.9 net+319/med+3.5 | (°▼i-17.5pp (1/11) · p+20.5pp cap45.0 net+108/med+12.5) | ·i-0.9pp (139/692) · p-0.2pp cap22.7 net+850/med+0.2 | ▼i-3.5pp (34/179) · p+2.3pp cap24.8 net+67/med+0.2 |
| S1-H9 | keep-watching | (°▼i-13.2pp (2/19) · p+23.6pp cap45.0 net+263/med+12.8) | (°▼i-26.6pp (0/8) · p+25.0pp cap57.1 net+148/med+17.8) | ▼i-15.4pp (10/180) · p+1.0pp cap31.1 net+320/med+1.0 | ▼i-14.6pp (3/38) · p-6.2pp cap38.8 net-222/med-3.8 |
| S0-H10 | deprioritize | ▼i-8.3pp (45/293) · p-4.3pp cap27.0 net-240/med-1.4 | ▼i-14.5pp (8/66) · p+2.3pp cap33.2 net-62/med+1.9 | ·i+0.5pp (554/2580) · p-7.1pp cap18.4 net-1609/med-0.7 | ·i+0.2pp (161/708) · p-6.7pp cap24.9 net-798/med-1.2 |
| S0-H11 | keep-watching | ·i-1.2pp (71/316) · p+1.5pp cap33.1 net-647/med-2.4 | ·i+1.1pp (41/148) · p-1.4pp cap35.0 net+250/med-0.6 | ▼i-5.4pp (261/1674) · p-1.2pp cap22.7 net-606/med+0.3 | ▼i-5.1pp (130/746) · p-3.3pp cap25.5 net-579/med+0.2 |
| S1-H11 | keep-watching | ▼i-5.6pp (28/155) · p-1.9pp cap33.2 net-617/med-0.7 | ▼i-2.3pp (9/37) · p-8.8pp cap34.0 net-466/med-15.7 | ▼i-5.0pp (336/2095) · p+2.6pp cap23.0 net+354/med+0.0 | ▼i-4.5pp (138/765) · p+2.2pp cap24.9 net+23/med+0.5 |
| S0-H12 | keep-watching | — | — | — | — |
| S0-H13 | keep-watching | (°▲i+26.3pp (1/2) · p+26.2pp cap37.0 net+28/med+13.8) | (°▲i+23.4pp (1/2) · p+25.0pp cap37.0 net+28/med+13.8) | ▲i+4.0pp (12/48) · p+0.4pp cap26.9 net-51/med-2.1 | ▲i+6.1pp (6/21) · p+10.8pp cap30.5 net+84/med+0.0 |
| S0-H14 | keep-watching | ▼i-8.1pp (46/294) · p-8.5pp cap24.7 net-695/med-1.9 | ▼i-8.9pp (11/62) · p-4.0pp cap27.0 net-81/med+3.1 | ·i+0.0pp (545/2594) · p-6.3pp cap19.5 net-1860/med-0.7 | ·i-0.5pp (160/726) · p-3.2pp cap24.7 net-270/med-0.6 |
| S0-H15 | keep-watching | — | — | — | — |
| S0-H16 | keep-watching | (°▼i-3.7pp (3/15) · p+2.9pp cap33.4 net+5/med+6.0) | — | ▼i-9.2pp (11/93) · p+0.1pp cap28.3 net+114/med-1.3 | (°▼i-22.5pp (0/1) · p-27.3pp cap— net-3/med-2.8) |
| S0-H17 | rows | ▲i+10.4pp (14/41) · p-6.7pp cap41.5 net+76/med+2.5 | (°▲i+9.1pp (5/14) · p+3.6pp cap40.0 net+32/med+4.4) | ·i-0.9pp (68/339) · p-1.6pp cap24.0 net+10/med-0.5 | ▲i+4.6pp (23/85) · p-2.6pp cap31.0 net+4/med+0.5 |
| S0-H18 | rows | ▼i-5.7pp (11/61) · p+4.1pp cap34.0 net+169/med-1.0 | ▼i-14.6pp (3/25) · p+11.0pp cap45.5 net+266/med+1.3 | ▼i-6.7pp (41/286) · p-1.5pp cap21.5 net-352/med+0.0 | ▼i-5.5pp (23/135) · p-7.3pp cap23.0 net-470/med-1.5 |
| S0-H19 | rows | ▼i-4.5pp (41/213) · p-2.7pp cap35.2 net-631/med-1.5 | ▼i-13.0pp (6/44) · p-13.6pp cap55.5 net-334/med-11.0 | ▼i-3.6pp (348/2005) · p-1.9pp cap26.0 net-2378/med-0.5 | ·i+0.0pp (91/405) · p-2.6pp cap31.2 net-755/med-1.5 |
| S0-H20 | rows | ▼i-9.7pp (2/50) · p-7.8pp cap62.0 [cls 37.8%/13.7%i] net-221/med-9.7 | ▼i-12.6pp (0/28) · p+1.6pp cap75.5 [cls 37.7%/12.6%i] net+241/med-5.2 | ▼i-7.3pp (18/528) · p+2.5pp cap28.5 [cls 42.0%/10.7%i] net+910/med-1.0 | ▼i-6.7pp (10/237) · p+2.1pp cap27.0 [cls 38.4%/10.9%i] net-654/med-4.6 |
| **union coverage** | | 59.9% (106/177) | 58.5% (31/53) | 81.2% (761/937) | 84.9% (213/251) |

### Dual-convention side-by-side — load-bearing patterns

| pattern | context | initiation | participation (cap) |
|---|---|---|---|
| Q1-H1 away cells (S0-H1) | uk100fut/forward | 20.8% (139/667) | 26.1% (cap 24.5) |
| Q1-H1 away cells (S0-H1) | ger40fut/forward | 22.0% (140/636) | 27.5% (cap 68.6) |
| Q1-H1 away cells (S0-H1) | nas100fut/forward | 20.9% (124/592) | 33.4% (cap 117.5) |
| Q1-H1 away cells (S0-H1) | us30fut/forward | 23.7% (229/967) | 29.5% (cap 112.5) |
| H2 forward (S0-H2) | uk100fut/forward | 17.5% (554/3162) | 24.2% (cap 26.5) |
| H2 forward (S0-H2) | ger40fut/forward | 17.6% (527/2986) | 23.8% (cap 68.7) |
| H2 forward (S0-H2) | nas100fut/forward | 16.6% (516/3110) | 27.1% (cap 120.7) |
| H2 forward (S0-H2) | us30fut/forward | 16.3% (599/3681) | 26.9% (cap 128.0) |
| H2 forward (S1-H2) | uk100fut/forward | 20.1% (463/2306) | 24.4% (cap 25.0) |
| H2 forward (S1-H2) | ger40fut/forward | 19.3% (416/2161) | 23.9% (cap 68.6) |
| H2 forward (S1-H2) | nas100fut/forward | 18.9% (422/2230) | 26.9% (cap 123.0) |
| H2 forward (S1-H2) | us30fut/forward | 18.2% (487/2673) | 26.1% (cap 122.2) |
| S0-H8 (either-dir) | uk100fut/backtest | 39.2% (136/347) | 46.7% (cap 16.2) |
| S0-H8 (either-dir) | ger40fut/backtest | 28.2% (66/234) | 53.8% (cap 35.5) |
| S0-H8 (either-dir) | nas100fut/backtest | 36.6% (117/320) | 43.4% (cap 69.4) |
| S0-H8 (either-dir) | us30fut/backtest | 26.7% (75/281) | 53.0% (cap 74.5) |
| S0-H6 (conditioned) | uk100fut/backtest | 15.3% (9/59) | 45.8% (cap 33.8) |
| S0-H6 (conditioned) | ger40fut/backtest | 2.8% (1/36) | 41.7% (cap 56.7) |
| S0-H6 (conditioned) | nas100fut/backtest | 17.2% (5/29) | 31.0% (cap 260.8) |
| S0-H6 (conditioned) | us30fut/backtest | 5.8% (3/52) | 21.2% (cap 164.5) |
| S0-H8 (either-dir) | uk100fut/forward | 33.4% (1057/3162) | 44.2% (cap 12.5) |
| S0-H8 (either-dir) | ger40fut/forward | 36.3% (1084/2986) | 44.4% (cap 33.2) |
| S0-H8 (either-dir) | nas100fut/forward | 33.1% (1030/3110) | 48.2% (cap 69.1) |
| S0-H8 (either-dir) | us30fut/forward | 33.8% (1243/3681) | 46.9% (cap 68.0) |
| S0-H6 (conditioned) | uk100fut/forward | 13.7% (83/604) | 45.5% (cap 25.8) |
| S0-H6 (conditioned) | ger40fut/forward | 14.7% (101/688) | 40.1% (cap 66.1) |
| S0-H6 (conditioned) | nas100fut/forward | 18.0% (105/583) | 38.6% (cap 120.7) |
| S0-H6 (conditioned) | us30fut/forward | 15.7% (113/721) | 41.7% (cap 140.0) |


Not graded:  — see register entries.

## Hypothesis Cards (page 2)

### H1 — 2 signals
*A climactic bar — extreme volume on a wide spread late in an extended move — marks exhaustion, and price then reverses against the climax direction.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H1**: see the register entry (status there is authoritative).
**S0-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+8.2pp (22/69) · p+0.8pp cap38.8 net+194/med+2.8 | ·i-0.2pp (139/667) · p+1.5pp cap24.5 net+123/med+0.0 |
| london | ▲i+5.2pp (7/22) · p+11.4pp cap38.5 net+133/med+3.0 | ·i+1.6pp (39/162) · p+1.1pp cap28.2 net-280/med-1.1 |
| overlap | (°▼i-16.7pp (0/2) · p+24.0pp cap27.5 net+35/med+17.7) | ·i-0.2pp (5/35) · p-17.4pp cap34.7 net+19/med+0.0 |
| ny_only | ▲i+18.9pp (9/22) · p+7.8pp cap46.9 net+17/med+1.6 | ▼i-2.1pp (36/209) · p+10.8pp cap27.2 net+326/med+0.5 |
| dead | (°▲i+2.5pp (4/12) · p+7.3pp cap15.3 net+30/med+1.1) | ▲i+8.9pp (31/85) · p+7.2pp cap14.7 net+110/med+1.7 |
| asia | (°▼i-3.4pp (2/11) · p-23.7pp cap59.3 net-22/med-2.6) | ▼i-4.7pp (28/176) · p+1.6pp cap17.6 net-53/med-1.0 |

- backtest payoff: right +639 / wrong -445 / net +194 pts; median per fire +2.75 (n=68)
- backtest best call: 2026-07-29 04:04 +105.2pts remaining (episode 102.8pts, major)
- backtest worst false alarm: 2026-07-23 12:17 -70.7pts adverse
- forward payoff: right +4389 / wrong -4267 / net +123 pts; median per fire +0.00 (n=665)
- forward best call: 2026-09-18 09:51 +148.5pts remaining (episode 130.0pts, major)
- forward worst false alarm: 2026-10-01 06:37 -92.0pts adverse
- earliness (backtest): median 35.3 pts of move remaining at fire (n=21)

**S1-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-3.7pp (1/5) · p-3.8pp cap59.3 net+9/med+3.0) | ▲i+5.0pp (13/50) · p-8.6pp cap22.8 net-18/med-1.4 |
| london | — | (°▲i+16.0pp (5/13) · p-4.2pp cap33.0 net-48/med-13.8) |
| overlap | — | (°▼i-14.5pp (0/5) · p-28.8pp cap— net-24/med-7.8) |
| ny_only | (°▼i-22.0pp (0/1) · p-10.4pp cap— net-13/med-13.3) | (°▼i-5.0pp (1/7) · p+17.9pp cap22.0 net+3/med-2.0) |
| dead | (°▼i-30.8pp (0/1) · p-17.7pp cap— net+3/med+3.0) | (°▲i+5.7pp (3/9) · p-17.5pp cap— net+10/med-1.6) |
| asia | (°▲i+11.7pp (1/3) · p+0.5pp cap59.3 net+19/med+5.5) | (°▲i+4.4pp (4/16) · p-12.6pp cap17.0 net+41/med-0.9) |

- backtest payoff: right +59 / wrong -50 / net +9 pts; median per fire +3.00 (n=5)
- backtest best call: 2026-07-29 04:04 +105.2pts remaining (episode 102.8pts, major)
- backtest worst false alarm: 2026-07-30 05:53 -37.6pts adverse
- forward payoff: right +242 / wrong -260 / net -18 pts; median per fire -1.35 (n=50)
- forward best call: 2026-11-25 11:37 +79.1pts remaining (episode 103.3pts, major)
- forward worst false alarm: 2026-11-19 16:53 -45.3pts adverse
- earliness (backtest): median 105.2 pts of move remaining at fire (n=1)

### H2 — 2 signals
*A failed probe beyond a prior extreme — an upthrust above or spring below that closes back inside — reverses against the probe.*
Grading: directional. Latest review: promote-candidate (recommendation).

**S0-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.6pp (80/347) · p+1.3pp cap34.5 net+781/med+1.5 | ▼i-3.5pp (554/3162) · p-0.4pp cap26.5 net+2470/med+0.3 |
| london | ▼i-4.1pp (18/80) · p+7.5pp cap39.6 net+521/med+9.2 | ▼i-6.6pp (107/674) · p+0.1pp cap33.0 net+443/med+0.4 |
| overlap | (°▼i-7.6pp (1/11) · p+1.3pp cap39.0 net+21/med+3.5) | ▼i-3.3pp (23/206) · p+3.2pp cap36.9 net+803/med+5.8 |
| ny_only | ▼i-5.6pp (9/55) · p+4.1pp cap40.8 net-487/med-2.5 | ▼i-2.3pp (135/792) · p+2.9pp cap30.2 net+928/med+0.2 |
| dead | ▼i-3.0pp (25/90) · p+1.2pp cap23.2 net+180/med+0.8 | ▼i-5.4pp (86/388) · p-0.5pp cap20.4 net+43/med+0.1 |
| asia | ▲i+2.7pp (27/111) · p-3.1pp cap29.8 net+546/med+2.7 | ▼i-2.2pp (203/1102) · p-0.6pp cap20.0 net+253/med+0.0 |

- backtest payoff: right +3270 / wrong -2490 / net +781 pts; median per fire +1.50 (n=347)
- backtest best call: 2026-07-30 04:03 +155.1pts remaining (episode 178.3pts, major)
- backtest worst false alarm: 2026-07-24 06:52 -98.0pts adverse
- forward payoff: right +22612 / wrong -20142 / net +2470 pts; median per fire +0.30 (n=3158)
- forward best call: 2026-11-04 03:18 +362.5pts remaining (episode 364.5pts, major)
- forward worst false alarm: 2026-09-01 08:00 -94.5pts adverse
- earliness (backtest): median 29.3 pts of move remaining at fire (n=37)

**S1-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.3pp (59/252) · p+0.8pp cap34.1 net+540/med+0.9 | ·i-0.9pp (463/2306) · p-0.2pp cap25.0 net+1126/med+0.2 |
| london | ·i+0.5pp (16/59) · p+7.2pp cap38.8 net+559/med+12.0 | ▼i-3.5pp (90/474) · p-0.1pp cap32.5 net-274/med-0.3 |
| overlap | (°▼i-7.6pp (1/11) · p+1.3pp cap39.0 net+21/med+3.5) | ▼i-2.5pp (17/142) · p+1.5pp cap35.5 net+395/med+4.2 |
| ny_only | ▼i-4.5pp (7/40) · p+4.6pp cap38.6 net-304/med-2.1 | ·i-0.9pp (103/561) · p+3.6pp cap30.4 net+1171/med+1.0 |
| dead | ▼i-6.2pp (15/61) · p+5.3pp cap23.0 net+201/med+0.8 | ▼i-3.9pp (73/308) · p+1.3pp cap20.3 net-71/med-0.2 |
| asia | ▲i+3.1pp (20/81) · p-8.1pp cap28.4 net+62/med-1.2 | ·i+1.3pp (180/821) · p-0.7pp cap19.3 net-95/med-0.2 |

- backtest payoff: right +2121 / wrong -1581 / net +540 pts; median per fire +0.95 (n=252)
- backtest best call: 2026-07-30 04:03 +155.1pts remaining (episode 178.3pts, major)
- backtest worst false alarm: 2026-07-29 19:00 -94.0pts adverse
- forward payoff: right +16028 / wrong -14902 / net +1126 pts; median per fire +0.20 (n=2303)
- forward best call: 2026-11-04 03:18 +362.5pts remaining (episode 364.5pts, major)
- forward worst false alarm: 2026-09-01 08:00 -94.5pts adverse
- earliness (backtest): median 32.1 pts of move remaining at fire (n=34)

### H3 — 1 signal
*Repeated absorption — high effort with no result — at a price level precedes a breakout through that level.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H3** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | ▲i+5.4pp (19/72) · p+1.8pp cap22.8 net-28/med-0.3 |
| london | — | (°▲i+5.3pp (5/18) · p+6.0pp cap35.1 net-10/med-1.1) |
| overlap | — | (°▲i+35.5pp (2/4) · p-28.8pp cap— net-76/med-17.1) |
| ny_only | — | (°▼i-6.8pp (1/8) · p-10.7pp cap— net-7/med+1.4) |
| dead | — | (°▲i+5.7pp (1/3) · p+49.2pp cap14.9 net+9/med-0.2) |
| asia | — | ▲i+5.0pp (10/39) · p-3.2pp cap18.0 net+55/med+1.5 |

- forward payoff: right +325 / wrong -354 / net -28 pts; median per fire -0.35 (n=72)
- forward best call: 2026-10-15 05:18 +82.8pts remaining (episode 84.5pts, major)
- forward worst false alarm: 2026-11-03 14:30 -44.0pts adverse

### H4 — 1 signal
*In an established trend, a quiet (low-volume) pullback resolves with trend resumption.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H4** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+19.2pp (3/7) · p-23.8pp cap— net+14/med+0.5) | (°▲i+50.4pp (5/7) · p-10.3pp cap33.5 net+6/med+1.0) |
| london | (°▼i-26.6pp (0/1) · p-25.0pp cap— net+6/med+5.5) | (°▲i+60.8pp (5/6) · p-27.3pp cap— net-2/med+0.0) |
| overlap | — | — |
| ny_only | (°▲i+28.0pp (3/6) · p-10.4pp cap— net+8/med-0.1) | — |
| dead | — | — |
| asia | — | (°▼i-20.6pp (0/1) · p+68.6pp cap33.5 net+8/med+8.5) |

- backtest payoff: right +27 / wrong -13 / net +14 pts; median per fire +0.50 (n=7)
- backtest best call: 2026-07-28 16:11 +11.3pts remaining (episode 28.8pts)
- backtest worst false alarm: 2026-07-28 16:11 -17.5pts adverse
- forward payoff: right +20 / wrong -13 / net +6 pts; median per fire +1.00 (n=7)
- forward best call: 2026-12-04 12:03 +27.0pts remaining (episode 30.0pts)
- forward worst false alarm: 2026-12-04 12:22 -9.2pts adverse
- earliness (backtest): median 11.3 pts of move remaining at fire (n=1)

### H5 — 1 signal
*A buying climax that extends far above its trend mean mean-reverts (climax-extension fade; registered short-side only).*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H5** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | (°▼i-21.0pp (0/2) · p+25.4pp cap24.2 net-8/med-4.2) |
| london | — | (°▼i-22.5pp (0/1) · p+72.7pp cap24.2 net-14/med-13.5) |
| overlap | — | — |
| ny_only | — | (°▼i-19.3pp (0/1) · p-10.7pp cap— net+5/med+5.0) |
| dead | — | — |
| asia | — | — |

- forward payoff: right +5 / wrong -14 / net -8 pts; median per fire -4.25 (n=2)
- forward worst false alarm: 2026-09-25 16:15 -2.2pts adverse

### H6 — 1 signal
*A wide-spread rejection bar at a session extreme (measured day-relative, volume-agnostic) reverses away from the extreme.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H6**: see the register entry (status there is authoritative).
- Question **Q2-H6**: see the register entry (status there is authoritative).
- Question **Q3-H6**: see the register entry (status there is authoritative).
**S0-H6** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+1.6pp (9/59) · p+8.0pp cap33.8 [cls 37.8%/13.7%i] net+391/med+5.7 | ▲i+3.0pp (83/604) · p+3.5pp cap25.8 [cls 42.0%/10.7%i] net+350/med+1.9 |
| london | ·i+0.3pp (4/31) · p+20.4pp cap32.9 [cls 37.7%/12.6%i] net+282/med+16.0 | ·i+1.6pp (38/303) · p+6.2pp cap26.8 [cls 38.4%/10.9%i] net+752/med+2.8 |
| overlap | (°▲i+32.2pp (3/6) · p-30.8pp cap— [cls 30.8%/17.8%i] net-87/med-15.4) | ▲i+7.7pp (17/84) · p+0.9pp cap30.3 [cls 37.2%/12.5%i] net-345/med-6.5 |
| ny_only | (°▲i+35.6pp (2/4) · p-20.5pp cap— [cls 20.5%/14.4%i] net+0/med+6.5) | ·i-1.9pp (3/34) · p-5.6pp cap33.6 [cls 23.2%/10.7%i] net+51/med+0.1 |
| dead | (°▼i-9.6pp (0/5) · p-19.1pp cap— [cls 19.1%/9.6%i] net-25/med-6.4) | (°▲i+38.9pp (8/15) · p+8.0pp cap25.1 [cls 25.3%/14.4%i] net+94/med+2.5) |
| asia | (°▼i-13.7pp (0/13) · p+24.4pp cap44.8 [cls 44.8%/13.7%i] net+220/med+5.7) | ·i+0.8pp (17/168) · p+3.9pp cap20.9 [cls 53.8%/9.3%i] net-201/med+1.3 |

- backtest payoff: right +818 / wrong -428 / net +391 pts; median per fire +5.70 (n=59)
- backtest best call: 2026-07-31 08:00 +72.8pts remaining (episode 70.3pts, major)
- backtest worst false alarm: 2026-07-22 08:07 -80.3pts adverse
- forward payoff: right +5625 / wrong -5275 / net +350 pts; median per fire +1.85 (n=604)
- forward best call: 2026-11-10 12:38 +87.7pts remaining (episode 93.0pts, major)
- forward worst false alarm: 2026-10-01 06:58 -100.0pts adverse
- earliness (backtest): median 21.6 pts of move remaining at fire (n=8)

### H7 — 1 signal
*Quiet decline at a session extreme is disguised accumulation: effortless (low-volume) weakness reverses UP once selling fails to attract participation (mirror: quiet advance at a high reverses down).*
Grading: directional + either-direction (dual). Latest review: keep-watching (recommendation).

- Question **Q1-H7**: see the register entry (status there is authoritative).
**S0-H7** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+4.0pp (31/112) · p+8.3pp cap30.3 net+7/med+2.8 | ▲i+3.3pp (149/613) · p+2.5pp cap24.2 net+278/med+0.7 |
| london | ▲i+2.7pp (12/41) · p+6.7pp cap27.3 net-217/med+2.7 | ▲i+3.7pp (54/206) · p+3.3pp cap27.5 net+10/med-0.3 |
| overlap | ▼i-3.7pp (3/23) · p+13.1pp cap38.8 net+227/med+8.7 | ▲i+6.7pp (18/85) · p-1.7pp cap34.0 net-152/med+0.5 |
| ny_only | (°·i-0.6pp (3/14) · p+3.9pp cap27.6 net-24/med+0.0) | ▲i+2.0pp (20/94) · p+1.0pp cap29.0 net+215/med+3.2 |
| dead | (°▲i+49.2pp (4/5) · p+2.3pp cap51.1 net+60/med+3.5) | ▼i-7.6pp (5/25) · p-1.5pp cap28.1 net+58/med-1.2 |
| asia | ▲i+9.4pp (9/29) · p+5.1pp cap20.7 net-38/med+0.7 | ▲i+5.0pp (52/203) · p+0.6pp cap16.8 net+147/med+0.8 |

- backtest payoff: right +1097 / wrong -1090 / net +7 pts; median per fire +2.80 (n=112)
- backtest best call: 2026-07-22 04:18 +132.7pts remaining (episode 139.7pts, major)
- backtest worst false alarm: 2026-07-30 06:55 -94.0pts adverse
- forward payoff: right +4353 / wrong -4076 / net +278 pts; median per fire +0.70 (n=613)
- forward best call: 2026-10-01 04:35 +166.3pts remaining (episode 175.3pts, major)
- forward worst false alarm: 2026-11-05 15:11 -91.3pts adverse
- earliness (backtest): median 25.9 pts of move remaining at fire (n=28)

**S0-H7 (either-dir)** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-4.1pp (43/112) · p+10.1pp cap18.5 | ▼i-3.6pp (216/613) · p+3.2pp cap14.0 |
| london | ▼i-5.3pp (17/41) · p+6.4pp cap22.7 | ▼i-4.8pp (77/206) · p+2.4pp cap18.3 |
| overlap | ·i-0.6pp (7/23) · p+9.8pp cap31.2 | ·i-1.6pp (23/85) · p+4.6pp cap14.1 |
| ny_only | (°▼i-17.5pp (3/14) · p+8.1pp cap13.4) | ▲i+4.2pp (37/94) · p-0.7pp cap20.0 |
| dead | (°▲i+26.6pp (4/5) · p-13.1pp cap51.1) | ▼i-13.5pp (9/25) · p-0.8pp cap14.4 |
| asia | ·i+1.6pp (12/29) · p+9.5pp cap10.1 | ▼i-3.2pp (70/203) · p-2.1pp cap11.0 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-22 04:18 +132.7pts remaining (episode 139.7pts, major)
- backtest worst false alarm: 2026-07-23 16:44 -25.7pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-10-01 04:35 +166.3pts remaining (episode 175.3pts, major)
- forward worst false alarm: 2026-11-04 10:35 -28.3pts adverse
- earliness (backtest): median 16.8 pts of move remaining at fire (n=40)

### H8 — 1 signal
*Reversal-signature bar anatomy (upthrust/spring) predicts imminent range expansion irrespective of direction.*
Grading: either-direction. Latest review: keep-watching (recommendation).

**S0-H8** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-3.3pp (136/347) · p+2.3pp cap16.2 | ▼i-5.4pp (1057/3162) · p-1.1pp cap12.5 |
| london | ▼i-15.6pp (25/80) · p+7.7pp cap33.1 | ▼i-5.7pp (246/674) · p-1.7pp cap22.0 |
| overlap | (°▼i-12.8pp (2/11) · p+3.4pp cap18.9) | ▼i-6.9pp (45/206) · p-0.8pp cap25.7 |
| ny_only | ▼i-8.0pp (17/55) · p+23.1pp cap6.9 | ▼i-5.4pp (236/792) · p+4.2pp cap16.1 |
| dead | ▼i-4.5pp (44/90) · p+1.3pp cap13.9 | ▼i-9.0pp (157/388) · p+3.0pp cap6.9 |
| asia | ▲i+3.4pp (48/111) · p-8.1pp cap19.0 | ▼i-3.9pp (373/1102) · p+0.7pp cap10.2 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-30 04:03 +155.1pts remaining (episode 178.3pts, major)
- backtest worst false alarm: 2026-07-30 11:13 -30.5pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-11-04 03:02 +364.0pts remaining (episode 364.5pts, major)
- forward worst false alarm: 2026-11-25 17:59 -42.8pts adverse
- earliness (backtest): median 27.3 pts of move remaining at fire (n=58)

### H9 — 2 signals
*Persistent lower-TF directional pressure that recruits expanding participation at the parent timeframe precedes continuation beyond what the parent label alone predicts; pressure without participation expansion does not.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q2-H9**: see the register entry (status there is authoritative).
**S0-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+5.4pp (16/55) · p+5.3pp cap31.9 net+319/med+3.5 | ·i-0.9pp (139/692) · p-0.2pp cap22.7 net+850/med+0.2 |
| london | (°▼i-17.5pp (1/11) · p+20.5pp cap45.0 net+108/med+12.5) | ▼i-3.5pp (34/179) · p+2.3pp cap24.8 net+67/med+0.2 |
| overlap | — | ▲i+25.8pp (27/67) · p+5.5pp cap31.7 net+364/med+1.5 |
| ny_only | (°▲i+19.7pp (5/12) · p+14.6pp cap69.9 net+115/med+2.8) | ·i-0.4pp (37/196) · p+5.6pp cap19.1 net+213/med+0.1 |
| dead | (°▼i-3.5pp (3/11) · p-8.6pp cap26.6 net+11/med+1.0) | ▼i-9.1pp (10/54) · p-8.2pp cap13.4 net-2/med+0.7 |
| asia | ▲i+11.7pp (7/21) · p+0.5pp cap13.5 net+86/med+6.8 | ▼i-4.8pp (31/196) · p-2.8pp cap16.4 net+207/med-0.2 |

- backtest payoff: right +558 / wrong -239 / net +319 pts; median per fire +3.50 (n=53)
- backtest best call: 2026-08-03 03:40 +73.2pts remaining (episode 81.3pts, major)
- backtest worst false alarm: 2026-07-30 09:15 -59.3pts adverse
- forward payoff: right +4066 / wrong -3216 / net +850 pts; median per fire +0.20 (n=682)
- forward best call: 2026-12-02 12:15 +90.8pts remaining (episode 92.3pts, major)
- forward worst false alarm: 2026-09-01 08:00 -94.5pts adverse
- earliness (backtest): median 15.6 pts of move remaining at fire (n=10)

**S1-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-13.2pp (2/19) · p+23.6pp cap45.0 net+263/med+12.8) | ▼i-15.4pp (10/180) · p+1.0pp cap31.1 net+320/med+1.0 |
| london | (°▼i-26.6pp (0/8) · p+25.0pp cap57.1 net+148/med+17.8) | ▼i-14.6pp (3/38) · p-6.2pp cap38.8 net-222/med-3.8 |
| overlap | — | (°▼i-14.5pp (0/12) · p+29.5pp cap38.2 net+225/med+17.1) |
| ny_only | (°▼i-22.0pp (0/4) · p+64.6pp cap69.9 net+105/med+31.6) | ▼i-15.8pp (2/57) · p+13.9pp cap34.7 net+131/med+0.8 |
| dead | (°▼i-10.8pp (1/5) · p+2.3pp cap26.6 net+6/med+2.3) | (°▼i-21.7pp (1/17) · p-5.7pp cap27.0 net+54/med+4.2) |
| asia | (°▲i+28.4pp (1/2) · p+17.2pp cap20.2 net+4/med+2.1) | ▼i-13.5pp (4/56) · p-4.6pp cap22.0 net+132/med+2.0 |

- backtest payoff: right +377 / wrong -114 / net +263 pts; median per fire +12.75 (n=18)
- backtest best call: 2026-07-19 23:10 +9.2pts remaining (episode 30.7pts)
- backtest worst false alarm: 2026-07-30 09:15 -59.3pts adverse
- forward payoff: right +1381 / wrong -1061 / net +320 pts; median per fire +1.00 (n=177)
- forward best call: 2026-10-15 04:30 +77.8pts remaining (episode 84.5pts, major)
- forward worst false alarm: 2026-09-01 08:00 -94.5pts adverse
- earliness (backtest): median 9.2 pts of move remaining at fire (n=1)

### H10 — 1 signal
*In an established 1-minute trend, no-demand/no-supply prints in the trend's direction signal continuation.*
Grading: directional. Latest review: deprioritize (recommendation).

**S0-H10** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-8.3pp (45/293) · p-4.3pp cap27.0 net-240/med-1.4 | ·i+0.5pp (554/2580) · p-7.1pp cap18.4 net-1609/med-0.7 |
| london | ▼i-14.5pp (8/66) · p+2.3pp cap33.2 net-62/med+1.9 | ·i+0.2pp (161/708) · p-6.7pp cap24.9 net-798/med-1.2 |
| overlap | (°▼i-16.7pp (0/7) · p-26.0pp cap— net+27/med+6.8) | ·i-0.8pp (28/205) · p-13.2pp cap27.6 net-58/med-0.2 |
| ny_only | ·i-1.5pp (17/83) · p-0.8pp cap25.3 net+51/med-1.5 | ▲i+5.9pp (161/640) · p-4.9pp cap19.3 net+289/med+0.0 |
| dead | ·i-0.2pp (11/36) · p-3.8pp cap11.5 net-110/med-2.5 | ·i-1.3pp (55/209) · p-5.1pp cap12.2 net-270/med-0.6 |
| asia | ▼i-12.7pp (9/101) · p-7.1pp cap25.8 net-147/med-1.5 | ▼i-2.4pp (149/818) · p-5.6pp cap12.1 net-770/med-1.2 |

- backtest payoff: right +1533 / wrong -1773 / net -240 pts; median per fire -1.40 (n=293)
- backtest best call: 2026-07-23 10:20 +90.0pts remaining (episode 104.8pts, major)
- backtest worst false alarm: 2026-07-28 13:10 -62.5pts adverse
- forward payoff: right +10918 / wrong -12527 / net -1609 pts; median per fire -0.70 (n=2575)
- forward best call: 2026-12-09 17:49 +136.9pts remaining (episode 136.4pts, major)
- forward worst false alarm: 2026-11-11 08:38 -55.5pts adverse
- earliness (backtest): median 19.4 pts of move remaining at fire (n=24)

### H11 — 2 signals
*Price entering a low-volume price zone traverses it faster than baseline; entering a high-volume node it stalls or reverses at above-baseline rates.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H11**: see the register entry (status there is authoritative).
- Question **Q2-H11**: see the register entry (status there is authoritative).
**S0-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-1.2pp (71/316) · p+1.5pp cap33.1 net-647/med-2.4 | ▼i-5.4pp (261/1674) · p-1.2pp cap22.7 net-606/med+0.3 |
| london | ·i+1.1pp (41/148) · p-1.4pp cap35.0 net+250/med-0.6 | ▼i-5.1pp (130/746) · p-3.3pp cap25.5 net-579/med+0.2 |
| overlap | ▲i+8.3pp (10/40) · p-18.5pp cap33.5 net-403/med-11.8 | ▼i-4.9pp (20/208) · p+2.0pp cap34.0 net+197/med+2.0 |
| ny_only | ▼i-6.2pp (6/38) · p+18.5pp cap34.0 net-267/med-1.6 | ·i-1.8pp (50/286) · p-0.2pp cap13.3 net+107/med+0.0 |
| dead | ▼i-15.8pp (3/20) · p+37.3pp cap18.5 net+59/med+0.7 | ▼i-11.9pp (11/70) · p+3.9pp cap17.9 net-142/med-2.0 |
| asia | ▼i-5.9pp (11/70) · p-4.2pp cap23.7 net-286/med-4.5 | ▼i-6.9pp (50/364) · p-3.1pp cap14.7 net-189/med+0.5 |

- backtest payoff: right +2555 / wrong -3203 / net -647 pts; median per fire -2.35 (n=316)
- backtest best call: 2026-07-22 04:16 +129.0pts remaining (episode 139.7pts, major)
- backtest worst false alarm: 2026-07-22 07:36 -96.5pts adverse
- forward payoff: right +10186 / wrong -10792 / net -606 pts; median per fire +0.30 (n=1674)
- forward best call: 2026-11-05 12:57 +193.0pts remaining (episode 190.0pts, major)
- forward worst false alarm: 2026-11-05 15:01 -107.0pts adverse
- earliness (backtest): median 25.6 pts of move remaining at fire (n=24)

**S1-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-5.6pp (28/155) · p-1.9pp cap33.2 net-617/med-0.7 | ▼i-5.0pp (336/2095) · p+2.6pp cap23.0 net+354/med+0.0 |
| london | ▼i-2.3pp (9/37) · p-8.8pp cap34.0 net-466/med-15.7 | ▼i-4.5pp (138/765) · p+2.2pp cap24.9 net+23/med+0.5 |
| overlap | ▼i-16.7pp (0/30) · p+4.0pp cap34.5 net+73/med-1.6 | ▼i-5.0pp (25/262) · p+2.9pp cap34.2 net+497/med+1.8 |
| ny_only | ▼i-7.7pp (6/42) · p+1.5pp cap20.8 net+75/med+0.7 | ▼i-7.2pp (37/305) · p+7.7pp cap26.8 net+240/med+0.0 |
| dead | (°▲i+44.2pp (3/4) · p-17.7pp cap— net-21/med-4.5) | ·i+0.1pp (31/112) · p-5.0pp cap14.7 net-176/med-1.0 |
| asia | ▲i+2.2pp (10/42) · p+0.5pp cap34.3 net-277/med-0.9 | ▼i-4.5pp (105/651) · p-2.1pp cap16.4 net-229/med-0.4 |

- backtest payoff: right +1033 / wrong -1650 / net -617 pts; median per fire -0.70 (n=155)
- backtest best call: 2026-07-24 03:18 +96.3pts remaining (episode 104.3pts, major)
- backtest worst false alarm: 2026-07-31 07:01 -103.0pts adverse
- forward payoff: right +13011 / wrong -12657 / net +354 pts; median per fire +0.00 (n=2095)
- forward best call: 2026-11-17 10:31 +122.0pts remaining (episode 122.8pts, major)
- forward worst false alarm: 2026-12-10 14:38 -77.7pts adverse
- earliness (backtest): median 22.8 pts of move remaining at fire (n=9)

### H12 — 1 signal
*A zone showing repeated visits with elevated volume, diminishing range-per-unit-volume, and drying pullback volume precedes a directional move away from the zone in the absorber's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H12** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H13 — 1 signal
*After price breaks out of the session value area on declining volume and reclaims it on expanding volume, it continues toward the far side of the value area.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H13** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+26.3pp (1/2) · p+26.2pp cap37.0 net+28/med+13.8) | ▲i+4.0pp (12/48) · p+0.4pp cap26.9 net-51/med-2.1 |
| london | (°▲i+23.4pp (1/2) · p+25.0pp cap37.0 net+28/med+13.8) | ▲i+6.1pp (6/21) · p+10.8pp cap30.5 net+84/med+0.0 |
| overlap | — | (°▲i+25.5pp (2/5) · p-8.8pp cap16.9 net-43/med-5.7) |
| ny_only | — | (°▼i-19.3pp (0/3) · p-10.7pp cap— net+8/med+4.3) |
| dead | — | (°▼i-27.6pp (0/1) · p-17.5pp cap— net-4/med-3.9) |
| asia | — | (°·i+1.6pp (4/18) · p-14.7pp cap12.8 net-95/med-1.9) |

- backtest payoff: right +28 / wrong +0 / net +28 pts; median per fire +13.75 (n=2)
- backtest best call: 2026-07-24 09:09 +43.2pts remaining (episode 42.7pts)
- backtest worst false alarm: 2026-07-24 09:09 -5.8pts adverse
- forward payoff: right +229 / wrong -280 / net -51 pts; median per fire -2.15 (n=48)
- forward best call: 2026-11-10 11:48 +83.5pts remaining (episode 93.0pts, major)
- forward worst false alarm: 2026-10-22 07:03 -29.0pts adverse
- earliness (backtest): median 43.2 pts of move remaining at fire (n=1)

### H14 — 1 signal
*Counter-trend No Demand / No Supply prints in an established trend mark absorption and precede trend continuation.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H14** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-8.1pp (46/294) · p-8.5pp cap24.7 net-695/med-1.9 | ·i+0.0pp (545/2594) · p-6.3pp cap19.5 net-1860/med-0.7 |
| london | ▼i-8.9pp (11/62) · p-4.0pp cap27.0 net-81/med+3.1 | ·i-0.5pp (160/726) · p-3.2pp cap24.7 net-270/med-0.6 |
| overlap | (°▼i-16.7pp (0/4) · p-1.0pp cap24.0 net+20/med+5.6) | ▼i-5.5pp (19/212) · p-9.9pp cap26.8 net-444/med-0.4 |
| ny_only | ▼i-5.8pp (16/99) · p-1.3pp cap24.5 net-174/med-3.1 | ▲i+5.9pp (164/650) · p-4.7pp cap21.5 net-204/med-0.7 |
| dead | ▲i+8.6pp (13/33) · p-11.6pp cap17.2 net-105/med-2.4 | ·i+1.2pp (67/233) · p-7.6pp cap14.4 net-321/med-0.7 |
| asia | ▼i-15.4pp (6/96) · p-12.0pp cap27.6 net-355/med-3.6 | ▼i-3.1pp (135/773) · p-5.8pp cap11.9 net-621/med-0.9 |

- backtest payoff: right +1293 / wrong -1989 / net -695 pts; median per fire -1.95 (n=294)
- backtest best call: 2026-07-31 11:45 +89.0pts remaining (episode 93.7pts, major)
- backtest worst false alarm: 2026-07-28 05:56 -59.0pts adverse
- forward payoff: right +11671 / wrong -13531 / net -1860 pts; median per fire -0.70 (n=2591)
- forward best call: 2026-10-19 04:36 +102.5pts remaining (episode 107.2pts, major)
- forward worst false alarm: 2026-12-02 14:30 -75.5pts adverse
- earliness (backtest): median 23.2 pts of move remaining at fire (n=25)

### H15 — 1 signal
*A range sweep followed by aggressive traversal to the opposite boundary continues toward the range's volume center.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H15** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H16 — 1 signal
*The opening session's direction predicts the closing session's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H16** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-3.7pp (3/15) · p+2.9pp cap33.4 net+5/med+6.0) | ▼i-9.2pp (11/93) · p+0.1pp cap28.3 net+114/med-1.3 |
| london | — | (°▼i-22.5pp (0/1) · p-27.3pp cap— net-3/med-2.8) |
| overlap | (°▲i+3.3pp (3/15) · p+0.7pp cap33.4 net+5/med+6.0) | ▼i-2.5pp (11/92) · p-3.8pp cap28.3 net+117/med-0.2 |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |

- backtest payoff: right +173 / wrong -169 / net +5 pts; median per fire +6.00 (n=15)
- backtest best call: 2026-08-03 15:00 +4.5pts remaining (episode 28.5pts)
- backtest worst false alarm: 2026-07-16 15:00 -61.7pts adverse
- forward payoff: right +793 / wrong -678 / net +114 pts; median per fire -1.30 (n=93)
- forward best call: 2026-12-17 16:00 +44.8pts remaining (episode 29.0pts)
- forward worst false alarm: 2026-11-10 16:00 -40.0pts adverse
- earliness (backtest): median -4.5 pts of move remaining at fire (n=3)

### H17 — 1 signal
*A climax reversal signal followed by absorption within five bars — effort meeting a quiet counter-party — marks a genuine exhaustion turn: the two-chapter story (exhaustion needs absorption to become reversal).*
Grading: directional. Latest review: rows (recommendation).

**S0-H17** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+10.4pp (14/41) · p-6.7pp cap41.5 net+76/med+2.5 | ·i-0.9pp (68/339) · p-1.6pp cap24.0 net+10/med-0.5 |
| london | (°▲i+9.1pp (5/14) · p+3.6pp cap40.0 net+32/med+4.4) | ▲i+4.6pp (23/85) · p-2.6pp cap31.0 net+4/med+0.5 |
| overlap | (°▼i-16.7pp (0/1) · p-26.0pp cap— net+12/med+12.0) | ·i+0.5pp (3/20) · p-13.8pp cap31.5 net-20/med+1.6 |
| ny_only | (°▲i+18.0pp (6/15) · p+2.9pp cap53.0 net+34/med+2.5) | ▼i-2.8pp (15/91) · p+1.4pp cap30.1 net+24/med-1.0 |
| dead | (°▲i+29.2pp (3/5) · p-17.7pp cap— net-5/med-1.3) | ▲i+16.8pp (16/36) · p+4.7pp cap9.8 net-17/med-0.3 |
| asia | (°▼i-21.6pp (0/6) · p-16.1pp cap60.8 net+3/med-2.3) | ▼i-10.3pp (11/107) · p+1.3pp cap17.5 net+19/med-0.5 |

- backtest payoff: right +396 / wrong -320 / net +76 pts; median per fire +2.50 (n=41)
- backtest best call: 2026-07-30 12:44 +66.8pts remaining (episode 77.3pts, major)
- backtest worst false alarm: 2026-07-23 12:18 -71.0pts adverse
- forward payoff: right +1992 / wrong -1982 / net +10 pts; median per fire -0.50 (n=338)
- forward best call: 2026-11-23 11:57 +110.8pts remaining (episode 100.3pts, major)
- forward worst false alarm: 2026-11-25 07:40 -48.0pts adverse
- earliness (backtest): median 26.1 pts of move remaining at fire (n=12)

### H18 — 1 signal
*A gap-traversal signal followed by a same-direction effortless print within five bars — travel meeting no opposition — continues: the map says vacuum, the tape confirms no resistance.*
Grading: directional. Latest review: rows (recommendation).

**S0-H18** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-5.7pp (11/61) · p+4.1pp cap34.0 net+169/med-1.0 | ▼i-6.7pp (41/286) · p-1.5pp cap21.5 net-352/med+0.0 |
| london | ▼i-14.6pp (3/25) · p+11.0pp cap45.5 net+266/med+1.3 | ▼i-5.5pp (23/135) · p-7.3pp cap23.0 net-470/med-1.5 |
| overlap | (°▲i+10.6pp (3/11) · p-7.8pp cap36.4 net-81/med-6.8) | ▼i-10.1pp (2/45) · p+11.2pp cap33.5 net+261/med+9.5 |
| ny_only | (°▲i+11.3pp (2/6) · p-10.4pp cap— net+11/med+0.1) | ·i+1.3pp (7/34) · p-1.9pp cap19.2 net+6/med+1.6 |
| dead | (°▼i-30.8pp (0/1) · p+82.3pp cap19.2 net+18/med+17.6) | (°▼i-10.9pp (2/12) · p-9.2pp cap21.0 net-60/med-7.2) |
| asia | (°▼i-4.9pp (3/18) · p-5.0pp cap22.3 net-44/med-1.9) | ▼i-8.9pp (7/60) · p-3.1pp cap14.2 net-88/med-0.2 |

- backtest payoff: right +650 / wrong -482 / net +169 pts; median per fire -1.00 (n=61)
- backtest best call: 2026-07-27 03:05 +77.3pts remaining (episode 83.2pts, major)
- backtest worst false alarm: 2026-07-30 14:37 -50.0pts adverse
- forward payoff: right +1900 / wrong -2252 / net -352 pts; median per fire +0.00 (n=286)
- forward best call: 2026-12-15 11:47 +111.7pts remaining (episode 113.8pts, major)
- forward worst false alarm: 2026-11-05 14:35 -97.8pts adverse
- earliness (backtest): median 16.0 pts of move remaining at fire (n=9)

### H19 — 1 signal
*A probe-failure reversal signal followed by continued wide-loud effort in the anchor bar's own close direction within five bars is NOT the start of the claimed reversal — a SUPPRESSION/FADE configuration, and it says so.*
Grading: directional. Latest review: rows (recommendation).

- Question **Q1-H19**: see the register entry (status there is authoritative).
**S0-H19** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-4.5pp (41/213) · p-2.7pp cap35.2 net-631/med-1.5 | ▼i-3.6pp (348/2005) · p-1.9pp cap26.0 net-2378/med-0.5 |
| london | ▼i-13.0pp (6/44) · p-13.6pp cap55.5 net-334/med-11.0 | ·i+0.0pp (91/405) · p-2.6pp cap31.2 net-755/med-1.5 |
| overlap | (°▼i-16.7pp (0/4) · p+24.0pp cap37.6 net+8/med+5.3) | ▼i-4.1pp (14/135) · p-3.6pp cap38.8 net-454/med-6.5 |
| ny_only | ▼i-12.9pp (3/33) · p+35.1pp cap41.7 net+263/med+0.7 | ▼i-4.4pp (82/550) · p+2.8pp cap30.7 net-851/med-1.0 |
| dead | ·i+1.1pp (23/72) · p-3.8pp cap21.2 net-100/med-0.8 | ▼i-7.5pp (48/239) · p+2.6pp cap20.4 net+149/med+0.3 |
| asia | ▼i-6.6pp (9/60) · p-11.1pp cap27.3 net-469/med-2.0 | ▼i-3.9pp (113/676) · p-2.0pp cap19.6 net-467/med+0.0 |

- backtest payoff: right +1487 / wrong -2118 / net -631 pts; median per fire -1.50 (n=213)
- backtest best call: 2026-07-27 03:04 +78.6pts remaining (episode 83.2pts, major)
- backtest worst false alarm: 2026-07-30 06:58 -85.0pts adverse
- forward payoff: right +13409 / wrong -15787 / net -2378 pts; median per fire -0.50 (n=2004)
- forward best call: 2026-11-04 03:03 +367.5pts remaining (episode 364.5pts, major)
- forward worst false alarm: 2026-10-01 06:51 -101.0pts adverse
- earliness (backtest): median 25.8 pts of move remaining at fire (n=22)

### H20 — 1 signal
*A wide-bar close-through of a session extreme (the same conditioned wide-bar class the retest anchor fires on; resolution = the close beyond the level, not a rejection back inside) initiates continuation in the break direction.*
Grading: directional. Latest review: rows (recommendation).

**S0-H20** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-9.7pp (2/50) · p-7.8pp cap62.0 [cls 37.8%/13.7%i] net-221/med-9.7 | ▼i-7.3pp (18/528) · p+2.5pp cap28.5 [cls 42.0%/10.7%i] net+910/med-1.0 |
| london | ▼i-12.6pp (0/28) · p+1.6pp cap75.5 [cls 37.7%/12.6%i] net+241/med-5.2 | ▼i-6.7pp (10/237) · p+2.1pp cap27.0 [cls 38.4%/10.9%i] net-654/med-4.6 |
| overlap | (°▼i-17.8pp (0/4) · p-30.8pp cap— [cls 30.8%/17.8%i] net-47/med-11.6) | ▼i-10.1pp (2/84) · p+10.4pp cap29.9 [cls 37.2%/12.5%i] net+671/med+7.7 |
| ny_only | (°▲i+10.6pp (1/4) · p-20.5pp cap— [cls 20.5%/14.4%i] net+29/med+7.3) | ▼i-3.2pp (3/40) · p-10.7pp cap26.7 [cls 23.2%/10.7%i] net-357/med-5.1 |
| dead | (°▲i+23.7pp (1/3) · p-19.1pp cap— [cls 19.1%/9.6%i] net-41/med-14.3) | (°▼i-3.3pp (1/9) · p-3.1pp cap13.7 [cls 25.3%/14.4%i] net-34/med-6.3) |
| asia | (°▼i-13.7pp (0/11) · p-8.4pp cap27.8 [cls 44.8%/13.7%i] net-404/med-29.8) | ▼i-8.0pp (2/158) · p+4.4pp cap35.0 [cls 53.8%/9.3%i] net+1284/med+2.0 |

- backtest payoff: right +648 / wrong -869 / net -221 pts; median per fire -9.65 (n=50)
- backtest best call: 2026-07-20 16:42 +48.5pts remaining (episode 41.7pts)
- backtest worst false alarm: 2026-07-24 06:50 -96.0pts adverse
- forward payoff: right +5795 / wrong -4884 / net +910 pts; median per fire -1.00 (n=528)
- forward best call: 2026-11-18 12:42 +90.3pts remaining (episode 100.3pts, major)
- forward worst false alarm: 2026-10-05 06:59 -71.2pts adverse
- earliness (backtest): median 31.9 pts of move remaining at fire (n=2)


---

# ger40 (ger40fut) — CANONICAL

Store span (1M, close ts): 2026-07-19 22:42:00+00:00 → 2026-12-23 21:59:00+00:00. Volume type: real futures volume (register 40 first-sync sanity; canonical verdict at this instrument's validation evening).

## Summary Matrix (page 1)

Engine `7cc2a8636` — OBSERVATIONAL signal scoreboard - move-detection, not trading; no fills exist here by construction; never validation (docs/hypothesis_lifecycle.md stage 4)

**Review labels are RECOMMENDATIONS — none actioned, review pending operator familiarity.** Cells: marker + precision LIFT vs that context's OWN chance rate, (hits/fires), payoff net/median points (directional rows; either-direction rows have no payoff by construction). ▲/▼ = beyond ±2pp of chance, · = within. (°…) = small-n (fires<20 or episodes<10): dimmed, excluded from any future label arithmetic. Read READING_GUIDE.md first; full detail in hypothesis_performance.json.

| H | label | backtest whole | backtest london | forward whole | forward london |
|---|---|---|---|---|---|
| *context* | | 110 ep; chance 23.4%dir/45.2%either | 28 ep; chance 26.3%dir/51.1%either | 915 ep; chance 24.3%dir/45.3%either | 240 ep; chance 26.3%dir/50.2%either |
| S0-H1 | keep-watching | ▼i-2.6pp (9/49) · p+11.3pp cap89.9 net-83/med+0.7 | (°▼i-21.1pp (0/5) · p+33.7pp cap89.9 net+198/med+39.9) | ·i+1.7pp (140/636) · p+3.2pp cap68.6 net-161/med+0.9 | ▲i+3.7pp (38/149) · p-1.5pp cap72.4 net-1482/med-9.3 |
| S1-H1 | keep-watching | (°▼i-21.0pp (0/3) · p-23.4pp cap— net-72/med-34.2) | (°▼i-21.1pp (0/1) · p-26.3pp cap— net-54/med-53.5) | ▲i+7.0pp (12/44) · p+0.7pp cap87.9 net+663/med+9.3 | (°▼i-6.4pp (2/13) · p-10.9pp cap72.5 net-94/med-1.0) |
| S0-H2 | promote-candidate | ▼i-9.9pp (26/234) · p+2.7pp cap76.2 net-661/med-5.2 | (°▼i-7.8pp (2/15) · p-13.0pp cap86.6 net+93/med+9.8) | ▼i-2.7pp (527/2986) · p-0.5pp cap68.7 net+289/med-0.2 | ▼i-3.6pp (105/577) · p-2.9pp cap103.9 net-615/med-2.5 |
| S1-H2 | promote-candidate | ▼i-9.6pp (20/176) · p+4.4pp cap76.2 net-760/med-8.3 | (°▼i-5.7pp (2/13) · p-10.9pp cap86.6 net+136/med+14.0) | ·i-1.0pp (416/2161) · p-0.4pp cap68.6 net-714/med-0.6 | ·i-1.2pp (86/418) · p-2.1pp cap102.8 net-310/med-3.3 |
| S0-H3 | keep-watching | (°▲i+4.0pp (2/8) · p-10.9pp cap70.3 net-28/med+2.0) | — | ▲i+4.7pp (27/108) · p+0.7pp cap36.0 net-343/med-1.6 | (°▼i-5.1pp (2/12) · p-9.6pp cap145.2 net-60/med-25.3) |
| S0-H4 | keep-watching | ▼i-9.2pp (4/34) · p+9.0pp cap50.2 net+72/med+10.0 | (°▲i+8.9pp (3/10) · p-16.3pp cap50.2 net-30/med-3.7) | ▼i-3.2pp (6/35) · p-21.4pp cap39.1 net-451/med+9.0 | (°▼i-21.8pp (0/3) · p-26.3pp cap— net-708/med-227.8) |
| S0-H5 | keep-watching | — | — | (°▼i-20.3pp (0/3) · p+9.0pp cap29.7 net-65/med+14.5) | (°▼i-21.8pp (0/1) · p-26.3pp cap— net-109/med-109.0) |
| S0-H6 | keep-watching | ▼i-11.0pp (1/36) · p+7.4pp cap56.7 [cls 34.3%/13.8%i] net-192/med-10.4 | (°▼i-4.3pp (1/18) · p-7.3pp cap78.7 [cls 35.1%/9.9%i] net-56/med-10.3) | ▲i+2.9pp (101/688) · p-1.3pp cap66.1 [cls 41.4%/11.8%i] net-5305/med-5.6 | ·i+0.3pp (38/353) · p-1.2pp cap70.7 [cls 39.2%/10.5%i] net-3042/med-7.4 |
| S0-H7 | keep-watching | ·i-0.7pp (12/59) · p+12.2pp cap97.8 net+761/med+4.2 | ▼i-11.1pp (2/20) · p+23.7pp cap86.9 net+719/med+33.0 | ▲i+2.8pp (139/601) · p+0.8pp cap68.0 net-2771/med-2.0 | ▲i+7.2pp (63/217) · p-1.0pp cap88.2 net-1473/med-8.3 |
| S0-H7 (either-dir) | keep-watching | ▼i-5.3pp (20/59) · p+19.2pp cap50.2 | ▼i-10.2pp (6/20) · p+23.9pp cap57.4 | ▼i-5.9pp (195/601) · p+5.4pp cap29.4 | ▼i-5.7pp (76/217) · p+6.5pp cap29.5 |
| S0-H8 | keep-watching | ▼i-11.0pp (66/234) · p+8.6pp cap35.5 | (°▼i-26.9pp (2/15) · p-31.1pp cap68.2) | ▼i-2.0pp (1084/2986) · p-0.9pp cap33.2 | ▼i-2.1pp (223/577) · p-4.6pp cap56.1 |
| S0-H9 | keep-watching | ▲i+4.0pp (13/52) · p-8.0pp cap55.5 net-426/med-4.1 | (°▼i-21.1pp (0/3) · p-26.3pp cap— net+17/med+22.6) | ▲i+3.6pp (176/736) · p-4.2pp cap61.4 net+493/med-0.5 | ·i-0.9pp (23/110) · p+6.4pp cap70.1 net+624/med+8.1 |
| S1-H9 | keep-watching | (°▼i-21.0pp (0/8) · p+26.6pp cap101.1 net-53/med+13.1) | — | ▼i-13.6pp (11/163) · p+0.9pp cap75.3 net+283/med-5.3 | ▼i-15.6pp (2/32) · p+1.8pp cap117.5 net+306/med+17.4 |
| S0-H10 | deprioritize | ▲i+5.5pp (39/147) · p-5.0pp cap51.4 net-391/med+3.2 | ▲i+2.0pp (9/39) · p-16.0pp cap80.6 net-463/med-12.5 | ▼i-3.2pp (408/2392) · p-3.5pp cap52.5 net+2123/med+1.2 | ·i+1.9pp (118/497) · p-3.0pp cap70.9 net-219/med+1.3 |
| S0-H11 | keep-watching | ·i+0.6pp (16/74) · p-4.5pp cap69.3 net-452/med-6.0 | (°▼i-21.1pp (0/14) · p-4.9pp cap73.1 net-472/med-58.8) | ·i-0.9pp (562/2895) · p+2.8pp cap63.0 net-1791/med-0.6 | ·i+0.7pp (262/1162) · p+1.1pp cap77.7 net-504/med+0.9 |
| S1-H11 | keep-watching | ·i+0.9pp (66/301) · p+7.2pp cap82.2 net+1221/med+5.2 | ▲i+10.1pp (35/112) · p+0.5pp cap84.4 net+267/med+1.2 | ▼i-3.8pp (494/2999) · p+2.8pp cap62.2 net+898/med+2.0 | ▼i-6.9pp (149/1002) · p+3.0pp cap74.1 net+1458/med+3.4 |
| S0-H12 | keep-watching | — | — | — | — |
| S0-H13 | keep-watching | (°▼i-4.3pp (1/6) · p+59.9pp cap74.2 net+397/med+58.7) | (°▼i-21.1pp (0/2) · p+73.7pp cap116.8 net+181/med+90.7) | ▼i-10.3pp (3/30) · p+9.0pp cap62.0 net+7/med+4.3 | (°▼i-14.7pp (1/14) · p+2.3pp cap82.6 net-45/med-7.0) |
| S0-H14 | keep-watching | ·i-0.6pp (23/113) · p+3.1pp cap53.9 net+312/med+0.5 | ▼i-2.6pp (5/27) · p-11.5pp cap80.6 net-256/med-4.2 | ▼i-5.5pp (371/2508) · p-2.7pp cap53.0 net+2716/med+1.2 | ·i+0.2pp (118/536) · p-1.7pp cap70.8 net-1633/med-1.8 |
| S0-H15 | keep-watching | — | — | — | — |
| S0-H16 | keep-watching | (°▼i-21.0pp (0/10) · p-3.4pp cap126.3 net+8/med-16.3) | — | ▼i-9.5pp (10/93) · p-4.9pp cap80.4 net-328/med+8.1 | — |
| S0-H17 | rows | ·i+0.7pp (5/23) · p+7.0pp cap90.2 net+36/med+0.7 | (°▼i-21.1pp (0/3) · p+40.4pp cap96.2 net+198/med+78.9) | ▲i+4.0pp (78/321) · p+0.9pp cap59.2 net+539/med+0.3 | ▲i+5.3pp (23/85) · p-2.8pp cap76.8 net-513/med-4.8 |
| S0-H18 | rows | (°·i-1.0pp (3/15) · p-10.1pp cap102.0 net-232/med-14.3) | (°▼i-21.1pp (0/3) · p+7.0pp cap135.4 net-19/med-38.6) | ▼i-5.5pp (81/548) · p+7.5pp cap68.0 net-547/med-0.6 | ▼i-4.5pp (45/260) · p+4.5pp cap75.7 net-1019/med-2.5 |
| S0-H19 | rows | ▼i-4.0pp (25/147) · p+6.5pp cap74.2 net+179/med+3.6 | (°▼i-10.0pp (1/9) · p-26.3pp cap— net-51/med-14.3) | ·i-0.3pp (375/1876) · p+0.1pp cap72.8 net+1076/med-0.1 | ▲i+5.4pp (88/324) · p-1.6pp cap95.9 net+680/med-0.1 |
| S0-H20 | rows | ▼i-13.8pp (0/35) · p+5.7pp cap57.3 [cls 34.3%/13.8%i] net-450/med-4.3 | (°▼i-9.9pp (0/19) · p+7.0pp cap61.4 [cls 35.1%/9.9%i] net+20/med+11.4) | ▼i-7.5pp (27/627) · p-0.1pp cap69.4 [cls 41.4%/11.8%i] net+3621/med+3.6 | ▼i-7.4pp (9/294) · p-0.8pp cap73.9 [cls 39.2%/10.5%i] net+1114/med+1.9 |
| **union coverage** | | 47.3% (52/110) | 35.7% (10/28) | 82.4% (754/915) | 87.5% (210/240) |

Not graded:  — see register entries.

## Hypothesis Cards (page 2)

### H1 — 2 signals
*A climactic bar — extreme volume on a wide spread late in an extended move — marks exhaustion, and price then reverses against the climax direction.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H1**: see the register entry (status there is authoritative).
**S0-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-2.6pp (9/49) · p+11.3pp cap89.9 net-83/med+0.7 | ·i+1.7pp (140/636) · p+3.2pp cap68.6 net-161/med+0.9 |
| london | (°▼i-21.1pp (0/5) · p+33.7pp cap89.9 net+198/med+39.9) | ▲i+3.7pp (38/149) · p-1.5pp cap72.4 net-1482/med-9.3 |
| overlap | — | ·i-0.6pp (5/33) · p+10.0pp cap117.1 net+512/med+28.7 |
| ny_only | (°▼i-19.1pp (0/10) · p+18.7pp cap83.5 net-289/med-3.9) | ·i-1.2pp (30/193) · p+14.2pp cap73.0 net+1203/med+6.3 |
| dead | (°▲i+3.4pp (2/7) · p+40.7pp cap89.2 net+93/med+34.1) | ▲i+13.2pp (29/78) · p+2.3pp cap58.9 net-59/med-0.2 |
| asia | ▲i+3.0pp (7/27) · p-5.6pp cap94.2 net-85/med-12.0 | ·i-0.5pp (38/183) · p+2.4pp cap45.1 net-334/med+1.7 |

- backtest payoff: right +1327 / wrong -1411 / net -83 pts; median per fire +0.70 (n=49)
- backtest best call: 2026-07-29 03:13 +188.0pts remaining (episode 269.7pts, major)
- backtest worst false alarm: 2026-07-29 19:11 -164.0pts adverse
- forward payoff: right +11827 / wrong -11988 / net -161 pts; median per fire +0.95 (n=634)
- forward best call: 2026-11-04 03:06 +705.5pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-11-23 13:56 -213.9pts adverse
- earliness (backtest): median 98.4 pts of move remaining at fire (n=8)

**S1-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-21.0pp (0/3) · p-23.4pp cap— net-72/med-34.2) | ▲i+7.0pp (12/44) · p+0.7pp cap87.9 net+663/med+9.3 |
| london | (°▼i-21.1pp (0/1) · p-26.3pp cap— net-54/med-53.5) | (°▼i-6.4pp (2/13) · p-10.9pp cap72.5 net-94/med-1.0) |
| overlap | — | (°▲i+84.2pp (1/1) · p-26.4pp cap— net+31/med+30.6) |
| ny_only | — | (°▲i+3.3pp (2/10) · p+9.8pp cap109.6 net+164/med+9.2) |
| dead | — | (°▲i+13.5pp (3/8) · p+20.6pp cap140.1 net+362/med+19.9) |
| asia | (°▼i-22.9pp (0/2) · p-31.5pp cap— net-19/med-9.3) | (°▲i+12.0pp (4/12) · p+0.7pp cap56.5 net+200/med+13.8) |

- backtest payoff: right +16 / wrong -88 / net -72 pts; median per fire -34.20 (n=3)
- backtest worst false alarm: 2026-07-28 10:36 -60.8pts adverse
- forward payoff: right +1086 / wrong -423 / net +663 pts; median per fire +9.30 (n=43)
- forward best call: 2026-11-06 05:01 +286.4pts remaining (episode 270.2pts, major)
- forward worst false alarm: 2026-11-03 12:48 -157.6pts adverse

### H2 — 2 signals
*A failed probe beyond a prior extreme — an upthrust above or spring below that closes back inside — reverses against the probe.*
Grading: directional. Latest review: promote-candidate (recommendation).

**S0-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-9.9pp (26/234) · p+2.7pp cap76.2 net-661/med-5.2 | ▼i-2.7pp (527/2986) · p-0.5pp cap68.7 net+289/med-0.2 |
| london | (°▼i-7.8pp (2/15) · p-13.0pp cap86.6 net+93/med+9.8) | ▼i-3.6pp (105/577) · p-2.9pp cap103.9 net-615/med-2.5 |
| overlap | (°▼i-13.4pp (0/11) · p-14.6pp cap122.7 net-195/med-38.7) | ·i-1.1pp (32/217) · p-1.1pp cap102.4 net+30/med-1.5 |
| ny_only | ▼i-9.3pp (6/61) · p+13.3pp cap77.0 net-1116/med-16.7 | ▼i-3.5pp (106/802) · p+5.9pp cap79.8 net+57/med-0.2 |
| dead | ▼i-9.8pp (8/52) · p+6.7pp cap90.8 net+604/med+2.2 | ▼i-3.6pp (75/368) · p+7.0pp cap50.9 net+879/med+0.6 |
| asia | ▼i-12.4pp (10/95) · p+1.1pp cap75.6 net-47/med-10.6 | ·i-0.8pp (209/1022) · p-2.9pp cap50.2 net-62/med+0.3 |

- backtest payoff: right +4896 / wrong -5557 / net -661 pts; median per fire -5.20 (n=234)
- backtest best call: 2026-07-27 03:23 +214.5pts remaining (episode 245.3pts, major)
- backtest worst false alarm: 2026-07-29 19:00 -192.8pts adverse
- forward payoff: right +57675 / wrong -57386 / net +289 pts; median per fire -0.20 (n=2983)
- forward best call: 2026-11-04 02:58 +678.0pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-11-23 13:55 -322.2pts adverse
- earliness (backtest): median 99.1 pts of move remaining at fire (n=18)

**S1-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-9.6pp (20/176) · p+4.4pp cap76.2 net-760/med-8.3 | ·i-1.0pp (416/2161) · p-0.4pp cap68.6 net-714/med-0.6 |
| london | (°▼i-5.7pp (2/13) · p-10.9pp cap86.6 net+136/med+14.0) | ·i-1.2pp (86/418) · p-2.1pp cap102.8 net-310/med-3.3 |
| overlap | (°▼i-13.4pp (0/7) · p-9.4pp cap122.7 net-89/med-38.1) | ·i+0.1pp (24/151) · p-2.6pp cap91.4 net-749/med-4.6 |
| ny_only | ▼i-10.2pp (4/45) · p+17.6pp cap77.0 net-1094/med-25.7 | ▼i-3.1pp (77/568) · p+5.6pp cap88.9 net-72/med-0.1 |
| dead | ▼i-10.2pp (6/40) · p+11.1pp cap74.9 net+699/med+7.8 | ·i-0.8pp (63/272) · p+7.0pp cap51.5 net-73/med+0.4 |
| asia | ▼i-11.6pp (8/71) · p-0.5pp cap75.9 net-413/med-26.4 | ·i+0.8pp (166/752) · p-2.8pp cap50.6 net+490/med+0.1 |

- backtest payoff: right +3792 / wrong -4553 / net -760 pts; median per fire -8.35 (n=176)
- backtest best call: 2026-07-29 03:05 +193.7pts remaining (episode 269.7pts, major)
- backtest worst false alarm: 2026-07-29 19:00 -192.8pts adverse
- forward payoff: right +41350 / wrong -42064 / net -714 pts; median per fire -0.60 (n=2159)
- forward best call: 2026-11-04 03:16 +698.1pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-12-11 09:51 -221.2pts adverse
- earliness (backtest): median 99.1 pts of move remaining at fire (n=16)

### H3 — 1 signal
*Repeated absorption — high effort with no result — at a price level precedes a breakout through that level.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H3** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+4.0pp (2/8) · p-10.9pp cap70.3 net-28/med+2.0) | ▲i+4.7pp (27/108) · p+0.7pp cap36.0 net-343/med-1.6 |
| london | — | (°▼i-5.1pp (2/12) · p-9.6pp cap145.2 net-60/med-25.3) |
| overlap | — | (°▼i-15.8pp (0/5) · p-6.4pp cap115.9 net-138/med-23.3) |
| ny_only | (°▲i+20.9pp (2/5) · p+8.7pp cap70.3 net+132/med+41.2) | (°▲i+3.3pp (3/15) · p-10.2pp cap— net-27/med-6.4) |
| dead | — | — |
| asia | (°▼i-22.9pp (0/3) · p-31.5pp cap— net-160/med-56.5) | ▲i+7.6pp (22/76) · p-1.0pp cap30.6 net-118/med+0.5 |

- backtest payoff: right +132 / wrong -160 / net -28 pts; median per fire +2.00 (n=8)
- backtest best call: 2026-07-27 18:10 +51.7pts remaining (episode 62.9pts)
- backtest worst false alarm: 2026-07-30 01:57 -65.7pts adverse
- forward payoff: right +1333 / wrong -1676 / net -343 pts; median per fire -1.60 (n=108)
- forward best call: 2026-09-15 05:07 +225.3pts remaining (episode 279.3pts, major)
- forward worst false alarm: 2026-12-07 00:20 -141.5pts adverse
- earliness (backtest): median 51.7 pts of move remaining at fire (n=1)

### H4 — 1 signal
*In an established trend, a quiet (low-volume) pullback resolves with trend resumption.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H4** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-9.2pp (4/34) · p+9.0pp cap50.2 net+72/med+10.0 | ▼i-3.2pp (6/35) · p-21.4pp cap39.1 net-451/med+9.0 |
| london | (°▲i+8.9pp (3/10) · p-16.3pp cap50.2 net-30/med-3.7) | (°▼i-21.8pp (0/3) · p-26.3pp cap— net-708/med-227.8) |
| overlap | (°▼i-13.4pp (0/6) · p+9.6pp cap59.3 net-4/med-8.4) | — |
| ny_only | (°▼i-19.1pp (0/6) · p+22.0pp cap25.4 net-9/med+10.8) | (°▼i-16.7pp (0/18) · p-10.2pp cap— net+276/med+18.5) |
| dead | (°·i-0.2pp (1/4) · p+8.6pp cap34.8 net-14/med+32.4) | (°▼i-24.0pp (0/3) · p-16.9pp cap— net+22/med+8.0) |
| asia | (°▼i-22.9pp (0/8) · p+31.0pp cap61.0 net+129/med+17.4) | (°▲i+33.2pp (6/11) · p-23.5pp cap39.1 net-40/med+7.8) |

- backtest payoff: right +556 / wrong -484 / net +72 pts; median per fire +10.00 (n=33)
- backtest best call: 2026-08-03 11:48 +80.2pts remaining (episode 142.0pts, major)
- backtest worst false alarm: 2026-07-26 23:29 -102.8pts adverse
- forward payoff: right +415 / wrong -866 / net -451 pts; median per fire +9.00 (n=35)
- forward best call: 2026-11-12 02:17 +217.6pts remaining (episode 196.0pts, major)
- forward worst false alarm: 2026-11-05 14:06 -257.2pts adverse
- earliness (backtest): median 75.7 pts of move remaining at fire (n=2)

### H5 — 1 signal
*A buying climax that extends far above its trend mean mean-reverts (climax-extension fade; registered short-side only).*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H5** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | (°▼i-20.3pp (0/3) · p+9.0pp cap29.7 net-65/med+14.5) |
| london | — | (°▼i-21.8pp (0/1) · p-26.3pp cap— net-109/med-109.0) |
| overlap | — | — |
| ny_only | — | (°▼i-16.7pp (0/1) · p-10.2pp cap— net+14/med+14.5) |
| dead | — | — |
| asia | — | (°▼i-21.3pp (0/1) · p+67.4pp cap29.7 net+30/med+29.7) |

- forward payoff: right +44 / wrong -109 / net -65 pts; median per fire +14.50 (n=3)
- forward worst false alarm: 2026-11-23 14:15 -109.0pts adverse

### H6 — 1 signal
*A wide-spread rejection bar at a session extreme (measured day-relative, volume-agnostic) reverses away from the extreme.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H6**: see the register entry (status there is authoritative).
- Question **Q2-H6**: see the register entry (status there is authoritative).
- Question **Q3-H6**: see the register entry (status there is authoritative).
**S0-H6** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-11.0pp (1/36) · p+7.4pp cap56.7 [cls 34.3%/13.8%i] net-192/med-10.4 | ▲i+2.9pp (101/688) · p-1.3pp cap66.1 [cls 41.4%/11.8%i] net-5305/med-5.6 |
| london | (°▼i-4.3pp (1/18) · p-7.3pp cap78.7 [cls 35.1%/9.9%i] net-56/med-10.3) | ·i+0.3pp (38/353) · p-1.2pp cap70.7 [cls 39.2%/10.5%i] net-3042/med-7.4 |
| overlap | (°▼i-13.5pp (0/1) · p+72.1pp cap122.7 [cls 27.9%/13.5%i] net+108/med+108.3) | ▲i+7.8pp (20/84) · p-8.3pp cap78.4 [cls 33.3%/16.0%i] net-2048/med-23.6 |
| ny_only | — | ▼i-5.0pp (2/42) · p+0.7pp cap82.6 [cls 25.5%/9.8%i] net+14/med-4.3 |
| dead | (°▼i-12.5pp (0/3) · p-25.0pp cap— [cls 25.0%/12.5%i] net+29/med+13.4) | (°▲i+16.5pp (2/7) · p+31.7pp cap110.0 [cls 25.4%/12.1%i] net+399/med+24.1) |
| asia | (°▼i-20.1pp (0/14) · p+27.9pp cap40.0 [cls 36.4%/20.1%i] net-274/med-21.8) | ▲i+6.7pp (39/202) · p+2.3pp cap49.2 [cls 50.2%/12.6%i] net-629/med+0.5 |

- backtest payoff: right +682 / wrong -874 / net -192 pts; median per fire -10.40 (n=36)
- backtest best call: 2026-07-28 12:35 +146.2pts remaining (episode 195.2pts, major)
- backtest worst false alarm: 2026-08-03 07:10 -108.0pts adverse
- forward payoff: right +13850 / wrong -19155 / net -5305 pts; median per fire -5.60 (n=688)
- forward best call: 2026-09-29 04:53 +200.3pts remaining (episode 208.9pts, major)
- forward worst false alarm: 2026-11-20 15:04 -221.2pts adverse
- earliness (backtest): median 146.2 pts of move remaining at fire (n=1)

### H7 — 1 signal
*Quiet decline at a session extreme is disguised accumulation: effortless (low-volume) weakness reverses UP once selling fails to attract participation (mirror: quiet advance at a high reverses down).*
Grading: directional + either-direction (dual). Latest review: keep-watching (recommendation).

- Question **Q1-H7**: see the register entry (status there is authoritative).
**S0-H7** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.7pp (12/59) · p+12.2pp cap97.8 net+761/med+4.2 | ▲i+2.8pp (139/601) · p+0.8pp cap68.0 net-2771/med-2.0 |
| london | ▼i-11.1pp (2/20) · p+23.7pp cap86.9 net+719/med+33.0 | ▲i+7.2pp (63/217) · p-1.0pp cap88.2 net-1473/med-8.3 |
| overlap | (°▼i-6.7pp (1/15) · p+23.0pp cap91.3 net+56/med-29.0) | ·i-0.7pp (14/93) · p-2.7pp cap90.5 net-710/med-5.8 |
| ny_only | (°▼i-2.4pp (1/6) · p+5.4pp cap101.1 net+59/med+7.7) | ·i-1.5pp (14/92) · p-0.4pp cap63.5 net-198/med+0.1 |
| dead | (°▲i+24.8pp (2/4) · p+8.6pp cap128.8 net-15/med-28.8) | (°·i-0.5pp (4/17) · p+0.7pp cap34.2 net-47/med-5.6) |
| asia | (°▲i+20.0pp (6/14) · p-17.2pp cap99.9 net-58/med-10.2) | ▲i+2.9pp (44/182) · p+1.5pp cap50.8 net-343/med+2.5 |

- backtest payoff: right +1756 / wrong -995 / net +761 pts; median per fire +4.20 (n=59)
- backtest best call: 2026-07-27 03:04 +247.0pts remaining (episode 245.3pts, major)
- backtest worst false alarm: 2026-07-27 13:57 -91.8pts adverse
- forward payoff: right +11028 / wrong -13798 / net -2771 pts; median per fire -2.00 (n=601)
- forward best call: 2026-11-09 05:34 +392.9pts remaining (episode 395.5pts, major)
- forward worst false alarm: 2026-11-06 10:00 -242.5pts adverse
- earliness (backtest): median 74.6 pts of move remaining at fire (n=11)

**S0-H7 (either-dir)** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-5.3pp (20/59) · p+19.2pp cap50.2 | ▼i-5.9pp (195/601) · p+5.4pp cap29.4 |
| london | ▼i-10.2pp (6/20) · p+23.9pp cap57.4 | ▼i-5.7pp (76/217) · p+6.5pp cap29.5 |
| overlap | (°▼i-19.9pp (1/15) · p+33.4pp cap65.0) | ▼i-9.9pp (20/93) · p+0.6pp cap32.4 |
| ny_only | (°·i-0.7pp (2/6) · p+11.0pp cap52.5) | ·i-0.5pp (29/92) · p-0.5pp cap37.7 |
| dead | (°▲i+4.0pp (2/4) · p+43.1pp cap-2.7) | (°▼i-14.8pp (5/17) · p+3.2pp cap6.4) |
| asia | (°▲i+21.6pp (9/14) · p-16.5pp cap7.9) | ▼i-4.7pp (65/182) · p+1.4pp cap25.8 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-27 03:04 +247.0pts remaining (episode 245.3pts, major)
- backtest worst false alarm: 2026-07-29 11:19 -63.7pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-12-11 03:46 +393.5pts remaining (episode 395.4pts, major)
- forward worst false alarm: 2026-11-20 11:50 -92.3pts adverse
- earliness (backtest): median 74.6 pts of move remaining at fire (n=17)

### H8 — 1 signal
*Reversal-signature bar anatomy (upthrust/spring) predicts imminent range expansion irrespective of direction.*
Grading: either-direction. Latest review: keep-watching (recommendation).

**S0-H8** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-11.0pp (66/234) · p+8.6pp cap35.5 | ▼i-2.0pp (1084/2986) · p-0.9pp cap33.2 |
| london | (°▼i-26.9pp (2/15) · p-31.1pp cap68.2) | ▼i-2.1pp (223/577) · p-4.6pp cap56.1 |
| overlap | (°▼i-17.5pp (1/11) · p+17.0pp cap37.2) | ·i+0.4pp (69/217) · p+6.9pp cap34.6 |
| ny_only | ▼i-7.8pp (16/61) · p+35.1pp cap32.0 | ▼i-4.6pp (220/802) · p+9.2pp cap46.3 |
| dead | ▼i-13.3pp (17/52) · p+0.8pp cap53.2 | ▼i-3.2pp (151/368) · p+7.0pp cap34.5 |
| asia | ▼i-11.1pp (30/95) · p+8.0pp cap29.9 | ·i+0.8pp (421/1022) · p-4.0pp cap26.8 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-27 03:23 +214.5pts remaining (episode 245.3pts, major)
- backtest worst false alarm: 2026-07-27 16:30 -74.5pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-11-04 02:58 +678.0pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-11-05 17:08 -116.3pts adverse
- earliness (backtest): median 81.5 pts of move remaining at fire (n=26)

### H9 — 2 signals
*Persistent lower-TF directional pressure that recruits expanding participation at the parent timeframe precedes continuation beyond what the parent label alone predicts; pressure without participation expansion does not.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q2-H9**: see the register entry (status there is authoritative).
**S0-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+4.0pp (13/52) · p-8.0pp cap55.5 net-426/med-4.1 | ▲i+3.6pp (176/736) · p-4.2pp cap61.4 net+493/med-0.5 |
| london | (°▼i-21.1pp (0/3) · p-26.3pp cap— net+17/med+22.6) | ·i-0.9pp (23/110) · p+6.4pp cap70.1 net+624/med+8.1 |
| overlap | (°▼i-13.4pp (0/2) · p-23.7pp cap— net+112/med+55.8) | ▲i+7.3pp (15/65) · p+1.3pp cap69.6 net-270/med-5.1 |
| ny_only | ▲i+12.7pp (7/22) · p-6.8pp cap32.0 net-517/med-19.3 | ▲i+8.0pp (71/287) · p+1.6pp cap59.3 net+26/med+0.1 |
| dead | (°·i-0.2pp (3/12) · p+16.9pp cap101.1 net+200/med+3.0) | ▼i-7.1pp (10/59) · p-1.6pp cap33.0 net+186/med-0.6 |
| asia | (°·i+0.2pp (3/13) · p-8.4pp cap49.0 net-238/med-8.5) | ▲i+5.2pp (57/215) · p-8.9pp cap43.6 net-73/med-0.9 |

- backtest payoff: right +725 / wrong -1151 / net -426 pts; median per fire -4.10 (n=51)
- backtest best call: 2026-07-31 05:00 +184.4pts remaining (episode 184.2pts, major)
- backtest worst false alarm: 2026-07-29 18:45 -160.1pts adverse
- forward payoff: right +10261 / wrong -9768 / net +493 pts; median per fire -0.50 (n=726)
- forward best call: 2026-11-19 13:45 +447.8pts remaining (episode 465.7pts, major)
- forward worst false alarm: 2026-11-25 17:30 -224.5pts adverse
- earliness (backtest): median 70.2 pts of move remaining at fire (n=7)

**S1-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-21.0pp (0/8) · p+26.6pp cap101.1 net-53/med+13.1) | ▼i-13.6pp (11/163) · p+0.9pp cap75.3 net+283/med-5.3 |
| london | — | ▼i-15.6pp (2/32) · p+1.8pp cap117.5 net+306/med+17.4 |
| overlap | (°▼i-13.4pp (0/1) · p-23.7pp cap— net+56/med+55.8) | (°▼i-15.8pp (0/7) · p+16.5pp cap102.4 net-148/med-32.6) |
| ny_only | (°▼i-19.1pp (0/2) · p-11.3pp cap— net-320/med-160.1) | ▼i-9.3pp (4/54) · p+15.7pp cap75.0 net+28/med-6.5 |
| dead | (°▼i-25.2pp (0/5) · p+63.6pp cap101.1 net+211/med+19.4) | ▼i-11.5pp (3/24) · p-0.2pp cap47.1 net+254/med+17.5 |
| asia | — | ▼i-17.0pp (2/46) · p-8.7pp cap65.3 net-158/med-11.1 |

- backtest payoff: right +294 / wrong -348 / net -53 pts; median per fire +13.05 (n=8)
- backtest worst false alarm: 2026-07-29 18:45 -160.1pts adverse
- forward payoff: right +3683 / wrong -3400 / net +283 pts; median per fire -5.30 (n=159)
- forward best call: 2026-09-18 10:00 +243.2pts remaining (episode 264.3pts, major)
- forward worst false alarm: 2026-11-25 17:30 -224.5pts adverse

### H10 — 1 signal
*In an established 1-minute trend, no-demand/no-supply prints in the trend's direction signal continuation.*
Grading: directional. Latest review: deprioritize (recommendation).

**S0-H10** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+5.5pp (39/147) · p-5.0pp cap51.4 net-391/med+3.2 | ▼i-3.2pp (408/2392) · p-3.5pp cap52.5 net+2123/med+1.2 |
| london | ▲i+2.0pp (9/39) · p-16.0pp cap80.6 net-463/med-12.5 | ·i+1.9pp (118/497) · p-3.0pp cap70.9 net-219/med+1.3 |
| overlap | (°▼i-13.4pp (0/9) · p-1.5pp cap59.5 net-114/med-21.0) | ▼i-2.5pp (26/195) · p+1.3pp cap62.6 net+760/med+8.7 |
| ny_only | ·i-1.5pp (6/34) · p+6.3pp cap46.2 net+237/med+4.4 | ·i-1.5pp (91/598) · p-1.5pp cap58.2 net+2748/med+3.8 |
| dead | (°▲i+3.4pp (4/14) · p-16.4pp cap— net-275/med-13.8) | ▼i-9.7pp (31/217) · p-4.9pp cap25.5 net-709/med-1.4 |
| asia | ▲i+16.3pp (20/51) · p-2.1pp cap51.4 net+224/med+6.3 | ▼i-5.3pp (142/885) · p-4.5pp cap40.8 net-458/med+0.7 |

- backtest payoff: right +1730 / wrong -2121 / net -391 pts; median per fire +3.20 (n=147)
- backtest best call: 2026-07-27 03:28 +219.3pts remaining (episode 245.3pts, major)
- backtest worst false alarm: 2026-08-03 06:31 -111.9pts adverse
- forward payoff: right +31482 / wrong -29359 / net +2123 pts; median per fire +1.20 (n=2390)
- forward best call: 2026-11-19 13:08 +459.7pts remaining (episode 465.7pts, major)
- forward worst false alarm: 2026-11-05 14:00 -261.9pts adverse
- earliness (backtest): median 81.0 pts of move remaining at fire (n=11)

### H11 — 2 signals
*Price entering a low-volume price zone traverses it faster than baseline; entering a high-volume node it stalls or reverses at above-baseline rates.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H11**: see the register entry (status there is authoritative).
- Question **Q2-H11**: see the register entry (status there is authoritative).
**S0-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+0.6pp (16/74) · p-4.5pp cap69.3 net-452/med-6.0 | ·i-0.9pp (562/2895) · p+2.8pp cap63.0 net-1791/med-0.6 |
| london | (°▼i-21.1pp (0/14) · p-4.9pp cap73.1 net-472/med-58.8) | ·i+0.7pp (262/1162) · p+1.1pp cap77.7 net-504/med+0.9 |
| overlap | (°·i-0.9pp (2/16) · p-17.5pp cap68.3 net-166/med-13.2) | ▼i-5.2pp (31/292) · p+1.0pp cap83.8 net+1502/med+7.8 |
| ny_only | (°▼i-19.1pp (0/4) · p-11.3pp cap— net-18/med-18.5) | ▲i+2.3pp (80/422) · p-1.4pp cap90.2 net-995/med-2.3 |
| dead | (°▲i+17.7pp (3/7) · p-2.1pp cap52.6 net+1/med+4.1) | ▼i-5.2pp (37/197) · p+4.9pp cap39.1 net-548/med-2.2 |
| asia | ▲i+10.4pp (11/33) · p-4.2pp cap70.3 net+203/med-1.1 | ▼i-2.8pp (152/822) · p+4.6pp cap39.8 net-1246/med-0.6 |

- backtest payoff: right +1359 / wrong -1811 / net -452 pts; median per fire -5.95 (n=74)
- backtest best call: 2026-07-31 04:52 +178.0pts remaining (episode 184.2pts, major)
- backtest worst false alarm: 2026-07-31 07:03 -171.6pts adverse
- forward payoff: right +54946 / wrong -56738 / net -1791 pts; median per fire -0.60 (n=2893)
- forward best call: 2026-11-19 13:23 +464.5pts remaining (episode 465.7pts, major)
- forward worst false alarm: 2026-11-05 14:33 -263.1pts adverse
- earliness (backtest): median 62.9 pts of move remaining at fire (n=8)

**S1-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+0.9pp (66/301) · p+7.2pp cap82.2 net+1221/med+5.2 | ▼i-3.8pp (494/2999) · p+2.8pp cap62.2 net+898/med+2.0 |
| london | ▲i+10.1pp (35/112) · p+0.5pp cap84.4 net+267/med+1.2 | ▼i-6.9pp (149/1002) · p+3.0pp cap74.1 net+1458/med+3.4 |
| overlap | ▼i-3.4pp (2/20) · p-13.7pp cap84.7 net+3/med+13.2 | ·i+0.1pp (48/301) · p-0.5pp cap84.7 net+814/med+5.5 |
| ny_only | ▼i-10.6pp (4/47) · p+10.0pp cap83.3 net+89/med+1.0 | ▼i-3.4pp (63/472) · p+1.0pp cap84.6 net+598/med+2.9 |
| dead | ▲i+10.1pp (12/34) · p+7.1pp cap86.7 net+169/med+5.3 | ▼i-6.1pp (30/168) · p+6.9pp cap44.0 net+239/med+2.8 |
| asia | ▼i-8.1pp (13/88) · p+16.2pp cap79.1 net+693/med+16.2 | ▼i-2.0pp (204/1056) · p+0.4pp cap47.5 net-2212/med+0.5 |

- backtest payoff: right +7407 / wrong -6186 / net +1221 pts; median per fire +5.20 (n=301)
- backtest best call: 2026-07-30 00:35 +150.2pts remaining (episode 237.6pts, major)
- backtest worst false alarm: 2026-07-29 19:32 -168.0pts adverse
- forward payoff: right +54383 / wrong -53485 / net +898 pts; median per fire +2.00 (n=2999)
- forward best call: 2026-09-08 23:27 +362.2pts remaining (episode 362.9pts, major)
- forward worst false alarm: 2026-11-06 09:45 -249.9pts adverse
- earliness (backtest): median 57.9 pts of move remaining at fire (n=22)

### H12 — 1 signal
*A zone showing repeated visits with elevated volume, diminishing range-per-unit-volume, and drying pullback volume precedes a directional move away from the zone in the absorber's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H12** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H13 — 1 signal
*After price breaks out of the session value area on declining volume and reclaims it on expanding volume, it continues toward the far side of the value area.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H13** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-4.3pp (1/6) · p+59.9pp cap74.2 net+397/med+58.7) | ▼i-10.3pp (3/30) · p+9.0pp cap62.0 net+7/med+4.3 |
| london | (°▼i-21.1pp (0/2) · p+73.7pp cap116.8 net+181/med+90.7) | (°▼i-14.7pp (1/14) · p+2.3pp cap82.6 net-45/med-7.0) |
| overlap | — | (°▼i-15.8pp (0/5) · p+13.6pp cap61.1 net+46/med-5.4) |
| ny_only | — | (°▲i+3.3pp (1/5) · p-10.2pp cap— net+62/med+13.2) |
| dead | (°▼i-25.2pp (0/1) · p+83.6pp cap74.2 net+51/med+51.0) | (°▼i-24.0pp (0/1) · p+83.1pp cap29.2 net+29/med+29.2) |
| asia | (°▲i+10.4pp (1/3) · p+35.2pp cap78.8 net+164/med+56.1) | (°·i-1.3pp (1/5) · p+27.4pp cap43.6 net-85/med+23.6) |

- backtest payoff: right +397 / wrong +0 / net +397 pts; median per fire +58.70 (n=6)
- backtest best call: 2026-07-28 02:15 +115.9pts remaining (episode 109.7pts, major)
- backtest worst false alarm: 2026-07-28 02:15 -2.8pts adverse
- forward payoff: right +442 / wrong -435 / net +7 pts; median per fire +4.35 (n=30)
- forward best call: 2026-08-21 09:44 +113.7pts remaining (episode 144.6pts, major)
- forward worst false alarm: 2026-10-08 06:01 -107.8pts adverse
- earliness (backtest): median 115.9 pts of move remaining at fire (n=1)

### H14 — 1 signal
*Counter-trend No Demand / No Supply prints in an established trend mark absorption and precede trend continuation.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H14** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.6pp (23/113) · p+3.1pp cap53.9 net+312/med+0.5 | ▼i-5.5pp (371/2508) · p-2.7pp cap53.0 net+2716/med+1.2 |
| london | ▼i-2.6pp (5/27) · p-11.5pp cap80.6 net-256/med-4.2 | ·i+0.2pp (118/536) · p-1.7pp cap70.8 net-1633/med-1.8 |
| overlap | (°▼i-13.4pp (0/11) · p-23.7pp cap— net-138/med-20.3) | ▼i-3.2pp (25/199) · p-2.3pp cap62.0 net+1383/med+12.1 |
| ny_only | ▼i-10.4pp (2/23) · p+27.8pp cap43.2 net+392/med+21.1 | ▼i-4.4pp (73/594) · p-2.0pp cap68.4 net+4027/med+4.2 |
| dead | (°▲i+19.2pp (4/9) · p-16.4pp cap— net-178/med-20.1) | ▼i-12.6pp (32/281) · p-5.5pp cap24.7 net-1179/med-1.2 |
| asia | ▲i+5.0pp (12/43) · p+8.0pp cap59.4 net+492/med+8.2 | ▼i-7.6pp (123/898) · p-1.4pp cap41.2 net+118/med+0.1 |

- backtest payoff: right +1733 / wrong -1421 / net +312 pts; median per fire +0.50 (n=113)
- backtest best call: 2026-07-31 04:56 +164.7pts remaining (episode 169.2pts, major)
- backtest worst false alarm: 2026-08-03 06:28 -123.0pts adverse
- forward payoff: right +34353 / wrong -31636 / net +2716 pts; median per fire +1.20 (n=2506)
- forward best call: 2026-11-19 12:57 +455.9pts remaining (episode 465.7pts, major)
- forward worst false alarm: 2026-11-05 14:05 -258.3pts adverse
- earliness (backtest): median 71.3 pts of move remaining at fire (n=7)

### H15 — 1 signal
*A range sweep followed by aggressive traversal to the opposite boundary continues toward the range's volume center.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H15** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H16 — 1 signal
*The opening session's direction predicts the closing session's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H16** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-21.0pp (0/10) · p-3.4pp cap126.3 net+8/med-16.3) | ▼i-9.5pp (10/93) · p-4.9pp cap80.4 net-328/med+8.1 |
| london | — | — |
| overlap | (°▼i-13.4pp (0/10) · p-3.7pp cap126.3 net+8/med-16.3) | ▼i-5.0pp (10/93) · p-7.0pp cap80.4 net-328/med+8.1 |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |

- backtest payoff: right +262 / wrong -254 / net +8 pts; median per fire -16.30 (n=10)
- backtest worst false alarm: 2026-07-27 15:00 -114.5pts adverse
- forward payoff: right +1793 / wrong -2121 / net -328 pts; median per fire +8.10 (n=93)
- forward best call: 2026-09-28 15:00 +184.1pts remaining (episode 221.4pts, major)
- forward worst false alarm: 2026-12-14 16:00 -166.7pts adverse

### H17 — 1 signal
*A climax reversal signal followed by absorption within five bars — effort meeting a quiet counter-party — marks a genuine exhaustion turn: the two-chapter story (exhaustion needs absorption to become reversal).*
Grading: directional. Latest review: rows (recommendation).

**S0-H17** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+0.7pp (5/23) · p+7.0pp cap90.2 net+36/med+0.7 | ▲i+4.0pp (78/321) · p+0.9pp cap59.2 net+539/med+0.3 |
| london | (°▼i-21.1pp (0/3) · p+40.4pp cap96.2 net+198/med+78.9) | ▲i+5.3pp (23/85) · p-2.8pp cap76.8 net-513/med-4.8 |
| overlap | — | (°▼i-4.0pp (2/17) · p+14.8pp cap83.8 net+92/med+7.2) |
| ny_only | (°▼i-19.1pp (0/2) · p-11.3pp cap— net-67/med-33.6) | ·i-1.8pp (11/74) · p+2.0pp cap57.9 net+494/med+4.8 |
| dead | (°▲i+14.8pp (2/5) · p+23.6pp cap109.2 net-58/med+0.7) | ▲i+23.2pp (17/36) · p-0.2pp cap41.2 net-87/med-3.2 |
| asia | (°·i+0.2pp (3/13) · p-8.4pp cap75.2 net-37/med-9.0) | ·i+1.6pp (25/109) · p+3.2pp cap39.5 net+552/med+1.0 |

- backtest payoff: right +670 / wrong -634 / net +36 pts; median per fire +0.70 (n=23)
- backtest best call: 2026-07-28 23:06 +114.4pts remaining (episode 208.8pts, major)
- backtest worst false alarm: 2026-07-28 23:06 -138.5pts adverse
- forward payoff: right +5129 / wrong -4589 / net +539 pts; median per fire +0.35 (n=320)
- forward best call: 2026-11-04 03:09 +715.5pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-11-05 14:48 -170.7pts adverse
- earliness (backtest): median 105.3 pts of move remaining at fire (n=4)

### H18 — 1 signal
*A gap-traversal signal followed by a same-direction effortless print within five bars — travel meeting no opposition — continues: the map says vacuum, the tape confirms no resistance.*
Grading: directional. Latest review: rows (recommendation).

**S0-H18** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°·i-1.0pp (3/15) · p-10.1pp cap102.0 net-232/med-14.3) | ▼i-5.5pp (81/548) · p+7.5pp cap68.0 net-547/med-0.6 |
| london | (°▼i-21.1pp (0/3) · p+7.0pp cap135.4 net-19/med-38.6) | ▼i-4.5pp (45/260) · p+4.5pp cap75.7 net-1019/med-2.5 |
| overlap | (°▼i-13.4pp (0/6) · p-23.7pp cap— net-52/med-6.5) | ▼i-3.9pp (8/67) · p+4.9pp cap99.5 net+306/med+1.8 |
| ny_only | — | ·i+1.5pp (10/55) · p+11.6pp cap114.6 net+587/med+0.7 |
| dead | (°▲i+74.8pp (1/1) · p-16.4pp cap— net-14/med-14.3) | (°▼i-7.3pp (3/18) · p+5.3pp cap39.9 net-430/med-14.9) |
| asia | (°▲i+17.1pp (2/5) · p-11.5pp cap68.5 net-146/med-6.4) | ▼i-11.2pp (15/148) · p+5.9pp cap55.5 net+10/med+2.3 |

- backtest payoff: right +233 / wrong -464 / net -232 pts; median per fire -14.30 (n=15)
- backtest best call: 2026-08-03 05:12 +128.8pts remaining (episode 142.4pts, major)
- backtest worst false alarm: 2026-07-31 06:36 -175.9pts adverse
- forward payoff: right +11647 / wrong -12194 / net -547 pts; median per fire -0.55 (n=548)
- forward best call: 2026-11-05 13:20 +386.0pts remaining (episode 440.8pts, major)
- forward worst false alarm: 2026-11-05 14:34 -290.1pts adverse
- earliness (backtest): median 70.1 pts of move remaining at fire (n=2)

### H19 — 1 signal
*A probe-failure reversal signal followed by continued wide-loud effort in the anchor bar's own close direction within five bars is NOT the start of the claimed reversal — a SUPPRESSION/FADE configuration, and it says so.*
Grading: directional. Latest review: rows (recommendation).

- Question **Q1-H19**: see the register entry (status there is authoritative).
**S0-H19** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-4.0pp (25/147) · p+6.5pp cap74.2 net+179/med+3.6 | ·i-0.3pp (375/1876) · p+0.1pp cap72.8 net+1076/med-0.1 |
| london | (°▼i-10.0pp (1/9) · p-26.3pp cap— net-51/med-14.3) | ▲i+5.4pp (88/324) · p-1.6pp cap95.9 net+680/med-0.1 |
| overlap | (°·i+0.9pp (1/7) · p+47.7pp cap75.9 net+81/med+40.1) | ▲i+4.5pp (28/138) · p+4.0pp cap122.5 net-385/med+1.5 |
| ny_only | ▼i-12.0pp (3/42) · p+33.9pp cap78.3 net+903/med+21.6 | ▼i-4.2pp (73/586) · p+8.6pp cap89.1 net+481/med-1.4 |
| dead | ▼i-2.5pp (10/44) · p-5.0pp cap58.4 net-463/med-4.3 | ·i+0.1pp (53/220) · p+1.7pp cap48.9 net-322/med+0.3 |
| asia | ·i-0.7pp (10/45) · p+1.8pp cap64.2 net-291/med+10.6 | ·i+0.6pp (133/608) · p-2.2pp cap54.9 net+622/med+0.5 |

- backtest payoff: right +3647 / wrong -3468 / net +179 pts; median per fire +3.60 (n=147)
- backtest best call: 2026-07-30 00:50 +147.0pts remaining (episode 237.6pts, major)
- backtest worst false alarm: 2026-07-29 18:59 -189.5pts adverse
- forward payoff: right +39175 / wrong -38098 / net +1076 pts; median per fire -0.05 (n=1876)
- forward best call: 2026-11-04 03:06 +705.5pts remaining (episode 687.7pts, major)
- forward worst false alarm: 2026-11-06 09:33 -259.2pts adverse
- earliness (backtest): median 93.6 pts of move remaining at fire (n=14)

### H20 — 1 signal
*A wide-bar close-through of a session extreme (the same conditioned wide-bar class the retest anchor fires on; resolution = the close beyond the level, not a rejection back inside) initiates continuation in the break direction.*
Grading: directional. Latest review: rows (recommendation).

**S0-H20** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-13.8pp (0/35) · p+5.7pp cap57.3 [cls 34.3%/13.8%i] net-450/med-4.3 | ▼i-7.5pp (27/627) · p-0.1pp cap69.4 [cls 41.4%/11.8%i] net+3621/med+3.6 |
| london | (°▼i-9.9pp (0/19) · p+7.0pp cap61.4 [cls 35.1%/9.9%i] net+20/med+11.4) | ▼i-7.4pp (9/294) · p-0.8pp cap73.9 [cls 39.2%/10.5%i] net+1114/med+1.9 |
| overlap | (°▼i-13.5pp (0/3) · p-27.9pp cap— [cls 27.9%/13.5%i] net-186/med-32.7) | ▼i-13.5pp (2/81) · p-3.7pp cap79.8 [cls 33.3%/16.0%i] net+653/med+10.5 |
| ny_only | — | ▲i+2.7pp (7/56) · p-5.9pp cap96.7 [cls 25.5%/9.8%i] net-316/med-7.3 |
| dead | (°▼i-12.5pp (0/3) · p+8.3pp cap44.1 [cls 25.0%/12.5%i] net-286/med-97.1) | (°·i-1.0pp (1/9) · p+19.0pp cap50.6 [cls 25.4%/12.1%i] net-291/med-6.5) |
| asia | (°▼i-20.1pp (0/10) · p+13.6pp cap57.7 [cls 36.4%/20.1%i] net+2/med+8.8) | ▼i-8.3pp (8/187) · p+7.0pp cap59.0 [cls 50.2%/12.6%i] net+2461/med+9.0 |

- backtest payoff: right +504 / wrong -954 / net -450 pts; median per fire -4.30 (n=35)
- backtest worst false alarm: 2026-07-27 13:49 -141.5pts adverse
- forward payoff: right +15753 / wrong -12132 / net +3621 pts; median per fire +3.60 (n=627)
- forward best call: 2026-11-19 13:35 +439.5pts remaining (episode 465.7pts, major)
- forward worst false alarm: 2026-12-11 09:32 -194.2pts adverse


---

# nas100 (nas100fut) — CANONICAL

Store span (1M, close ts): 2026-07-19 22:02:00+00:00 → 2026-12-24 18:14:00+00:00. Volume type: real futures volume (register 40 first-sync sanity; canonical verdict at this instrument's validation evening).

## Summary Matrix (page 1)

Engine `7cc2a8636` — OBSERVATIONAL signal scoreboard - move-detection, not trading; no fills exist here by construction; never validation (docs/hypothesis_lifecycle.md stage 4)

**Review labels are RECOMMENDATIONS — none actioned, review pending operator familiarity.** Cells: marker + precision LIFT vs that context's OWN chance rate, (hits/fires), payoff net/median points (directional rows; either-direction rows have no payoff by construction). ▲/▼ = beyond ±2pp of chance, · = within. (°…) = small-n (fires<20 or episodes<10): dimmed, excluded from any future label arithmetic. Read READING_GUIDE.md first; full detail in hypothesis_performance.json.

| H | label | backtest whole | backtest london | forward whole | forward london |
|---|---|---|---|---|---|
| *context* | | 113 ep; chance 22.1%dir/41.8%either | 41 ep; chance 31.0%dir/56.1%either | 990 ep; chance 23.3%dir/44.2%either | 306 ep; chance 30.8%dir/57.5%either |
| S0-H1 | keep-watching | ·i-0.9pp (7/34) · p+19.1pp cap182.2 net+122/med-15.7 | (°▲i+11.7pp (3/8) · p-18.5pp cap153.6 net-257/med-46.2) | ·i-0.5pp (124/592) · p+10.1pp cap117.5 net+6277/med+6.7 | ▲i+2.1pp (54/204) · p+4.5pp cap103.1 net+158/med+3.1 |
| S1-H1 | keep-watching | (°▲i+11.8pp (1/3) · p+44.6pp cap279.0 net+465/med+128.4) | — | ▲i+7.6pp (9/31) · p+18.6pp cap107.3 net+779/med+15.2 | (°▲i+13.1pp (3/8) · p+31.7pp cap78.2 net+364/med+50.4) |
| S0-H2 | promote-candidate | ▼i-3.1pp (59/320) · p-2.1pp cap156.4 net-3528/med-1.4 | ·i+1.3pp (16/59) · p-5.6pp cap106.7 net-313/med-30.0 | ▼i-4.8pp (516/3110) · p+3.8pp cap120.7 net+7547/med+0.9 | ▼i-2.5pp (158/721) · p+3.9pp cap104.4 net+1404/med+2.7 |
| S1-H2 | promote-candidate | ▼i-2.6pp (42/222) · p-0.9pp cap140.3 net-1379/med-4.2 | ▲i+4.4pp (13/43) · p-0.8pp cap97.1 net-382/med-31.5 | ▼i-2.5pp (422/2230) · p+3.6pp cap123.0 net+4954/med+1.8 | ·i+0.2pp (127/517) · p+4.2pp cap105.2 net+1856/med+3.7 |
| S0-H3 | keep-watching | (°▼i-21.5pp (0/1) · p+77.9pp cap105.8 net+106/med+105.8) | (°▼i-25.8pp (0/1) · p+69.0pp cap105.8 net+106/med+105.8) | ·i+0.6pp (9/41) · p+6.0pp cap140.1 net+86/med+0.6 | (°▲i+8.9pp (2/6) · p+2.5pp cap116.6 net+133/med+50.2) |
| S0-H4 | keep-watching | — | — | ▼i-4.7pp (10/60) · p+28.4pp cap56.1 net+845/med+17.3 | (°▼i-5.6pp (3/16) · p+25.4pp cap46.7 net+149/med+17.4) |
| S0-H5 | keep-watching | — | — | (°▲i+11.9pp (1/3) · p+10.0pp cap325.6 net-111/med-37.9) | (°▼i-24.4pp (0/2) · p+19.2pp cap325.6 net-73/med-36.4) |
| S0-H6 | keep-watching | ▲i+4.6pp (5/29) · p-8.2pp cap260.8 [cls 39.2%/12.6%i] net-232/med-11.8 | (°▲i+60.2pp (4/5) · p-38.3pp cap— [cls 38.3%/19.8%i] net-719/med-105.3) | ▲i+3.8pp (105/583) · p+1.4pp cap120.7 [cls 37.2%/14.2%i] net-6019/med-9.5 | ▲i+7.0pp (47/175) · p+6.2pp cap96.1 [cls 34.9%/19.9%i] net+77/med+2.4 |
| S0-H7 | keep-watching | ▼i-5.5pp (8/50) · p-0.1pp cap169.0 net+77/med-7.8 | (°·i-0.8pp (4/16) · p-6.0pp cap123.6 net-167/med-6.6) | ▲i+2.1pp (136/578) · p+3.0pp cap116.7 net+5333/med+10.1 | ▲i+4.5pp (48/166) · p+2.3pp cap115.8 net+792/med+9.3 |
| S0-H7 (either-dir) | keep-watching | ▼i-10.7pp (15/50) · p+4.2pp cap46.5 | (°▲i+2.2pp (8/16) · p+0.1pp cap23.3) | ▼i-5.8pp (199/578) · p+4.1pp cap66.4 | ▼i-3.3pp (71/166) · p+0.9pp cap67.8 |
| S0-H8 | keep-watching | ▼i-4.1pp (117/320) · p+1.6pp cap69.4 | ▼i-7.1pp (24/59) · p+4.9pp cap53.7 | ▼i-7.1pp (1030/3110) · p+4.0pp cap69.1 | ▼i-5.9pp (290/721) · p+2.1pp cap70.5 |
| S0-H9 | keep-watching | ▲i+2.4pp (21/88) · p+0.6pp cap129.2 net+593/med-4.3 | (°▼i-25.8pp (0/9) · p+2.3pp cap76.3 net+410/med+11.6) | ·i-1.2pp (222/1099) · p-1.2pp cap79.9 net+66/med-0.1 | ▼i-2.4pp (47/214) · p+3.8pp cap81.2 net+134/med+0.1 |
| S1-H9 | keep-watching | ▼i-13.5pp (2/25) · p+5.9pp cap265.9 net-373/med+10.8 | (°▼i-25.8pp (0/5) · p-31.0pp cap— net-57/med+2.3) | ▼i-16.1pp (9/171) · p+0.7pp cap183.9 net+1831/med+7.0 | ▼i-9.7pp (5/34) · p-1.4pp cap114.2 net+145/med+6.6 |
| S0-H10 | deprioritize | ·i+0.8pp (39/175) · p-6.1pp cap92.8 net+2743/med+15.3 | (°▼i-12.5pp (2/15) · p-17.7pp cap46.2 net-356/med-1.7) | ▼i-2.7pp (527/2825) · p-3.3pp cap75.0 net-3606/med-2.0 | ·i-1.3pp (163/705) · p-2.4pp cap66.1 net-68/med-3.6 |
| S0-H11 | keep-watching | ▼i-3.2pp (48/263) · p+2.2pp cap136.1 net+863/med+0.9 | ·i-1.6pp (22/91) · p-2.4pp cap113.7 net+264/med-3.9 | ▼i-4.0pp (754/4334) · p+2.1pp cap102.2 net+7373/med-0.6 | ▼i-3.4pp (271/1293) · p+4.9pp cap96.3 net+5352/med-0.7 |
| S1-H11 | keep-watching | ▼i-7.7pp (24/174) · p+3.2pp cap137.5 net+293/med-14.1 | ·i+0.6pp (14/53) · p-2.7pp cap109.7 net-436/med-14.7 | ▼i-3.1pp (692/3787) · p+2.4pp cap107.0 net+3996/med-0.2 | ▼i-2.7pp (232/1070) · p-3.5pp cap106.7 net-3706/med-3.0 |
| S0-H12 | keep-watching | — | — | — | — |
| S0-H13 | keep-watching | (°▼i-21.5pp (0/1) · p+77.9pp cap95.7 net+93/med+93.0) | (°▼i-25.8pp (0/1) · p+69.0pp cap95.7 net+93/med+93.0) | ·i+0.3pp (5/23) · p-1.6pp cap119.0 net-20/med-23.5 | (°▼i-24.4pp (0/3) · p+2.5pp cap119.0 net+25/med-42.8) |
| S0-H14 | keep-watching | ·i+1.3pp (38/167) · p-13.1pp cap66.9 net-692/med+6.9 | ▼i-10.4pp (4/26) · p-19.5pp cap41.8 net-1762/med-17.1 | ▼i-3.0pp (505/2740) · p-2.2pp cap80.8 net+3167/med-0.8 | ▼i-2.4pp (145/660) · p-4.3pp cap74.6 net-378/med-6.9 |
| S0-H15 | keep-watching | — | — | — | — |
| S0-H16 | keep-watching | (°▼i-11.5pp (1/10) · p+27.9pp cap121.0 net+274/med+0.1) | — | ▼i-13.0pp (8/95) · p+4.1pp cap109.5 net+294/med-10.4 | — |
| S0-H17 | rows | (°▼i-8.2pp (2/15) · p+17.9pp cap166.0 net+681/med+10.2) | (°▼i-5.8pp (1/5) · p+9.0pp cap125.1 net-18/med-23.3) | ·i-0.8pp (58/282) · p+7.6pp cap111.6 net+3476/med+6.9 | ·i-0.4pp (25/104) · p+2.9pp cap96.3 net-488/med-1.4 |
| S0-H18 | rows | ▼i-7.7pp (8/58) · p-8.3pp cap127.3 net-1784/med-23.8 | ▲i+3.4pp (7/24) · p-22.7pp cap111.1 net-559/med-16.3 | ▼i-7.0pp (97/673) · p+2.9pp cap115.7 net+3408/med-0.6 | ▼i-7.0pp (38/218) · p+3.1pp cap109.9 net+1584/med+2.1 |
| S0-H19 | rows | ·i-1.9pp (40/204) · p+0.9pp cap180.0 net+1513/med+6.5 | ▼i-15.3pp (4/38) · p-2.1pp cap98.9 net-152/med+12.8 | ▼i-2.3pp (404/2115) · p-0.1pp cap123.0 net-10266/med-3.0 | ▼i-3.7pp (95/458) · p-3.1pp cap107.9 net-3127/med-5.8 |
| S0-H20 | rows | ▼i-10.4pp (1/46) · p+8.6pp cap277.1 [cls 39.2%/12.6%i] net+1398/med+2.9 | (°▲i+13.5pp (1/3) · p-38.3pp cap— [cls 38.3%/19.8%i] net-182/med-90.2) | ▼i-9.9pp (27/632) · p+1.4pp cap126.4 [cls 37.2%/14.2%i] net+6258/med+5.8 | ▼i-13.5pp (11/173) · p-2.0pp cap78.0 [cls 34.9%/19.9%i] net+624/med+1.5 |
| **union coverage** | | 45.1% (51/113) | 39.0% (16/41) | 82.2% (814/990) | 83.0% (254/306) |

Not graded:  — see register entries.

## Hypothesis Cards (page 2)

### H1 — 2 signals
*A climactic bar — extreme volume on a wide spread late in an extended move — marks exhaustion, and price then reverses against the climax direction.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H1**: see the register entry (status there is authoritative).
**S0-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.9pp (7/34) · p+19.1pp cap182.2 net+122/med-15.7 | ·i-0.5pp (124/592) · p+10.1pp cap117.5 net+6277/med+6.7 |
| london | (°▲i+11.7pp (3/8) · p-18.5pp cap153.6 net-257/med-46.2) | ▲i+2.1pp (54/204) · p+4.5pp cap103.1 net+158/med+3.1 |
| overlap | — | ▲i+2.3pp (3/24) · p-4.4pp cap223.2 net+48/med-47.5 |
| ny_only | (°▼i-19.0pp (0/11) · p+50.6pp cap246.0 net-215/med-87.5) | ▼i-6.6pp (19/155) · p+18.3pp cap214.5 net+3940/med+22.6 |
| dead | (°▲i+31.1pp (4/8) · p+0.7pp cap406.7 net-181/med-23.6) | ·i+0.7pp (24/111) · p+15.4pp cap98.2 net+198/med-3.1 |
| asia | (°▼i-24.3pp (0/7) · p+51.6pp cap178.9 net+776/med+154.4) | ·i+1.0pp (24/98) · p+15.8pp cap114.6 net+1933/med+22.2 |

- backtest payoff: right +2899 / wrong -2777 / net +122 pts; median per fire -15.65 (n=34)
- backtest best call: 2026-07-29 18:02 +663.1pts remaining (episode 663.1pts, major)
- backtest worst false alarm: 2026-07-29 19:01 -712.5pts adverse
- forward payoff: right +26273 / wrong -19996 / net +6277 pts; median per fire +6.65 (n=590)
- forward best call: 2026-11-09 11:13 +856.1pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-05 15:54 -524.2pts adverse
- earliness (backtest): median 183.0 pts of move remaining at fire (n=8)

**S1-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+11.8pp (1/3) · p+44.6pp cap279.0 net+465/med+128.4) | ▲i+7.6pp (9/31) · p+18.6pp cap107.3 net+779/med+15.2 |
| london | — | (°▲i+13.1pp (3/8) · p+31.7pp cap78.2 net+364/med+50.4) |
| overlap | — | — |
| ny_only | — | (°▼i-18.9pp (0/5) · p+6.7pp cap117.9 net-182/med-28.0) |
| dead | (°▲i+31.1pp (1/2) · p+38.2pp cap406.7 net+337/med+168.5) | (°▲i+4.1pp (2/8) · p+36.6pp cap96.6 net+107/med+47.5) |
| asia | (°▼i-24.3pp (0/1) · p+80.2pp cap151.3 net+128/med+128.4) | (°▲i+16.5pp (4/10) · p+7.0pp cap299.4 net+490/med-24.6) |

- backtest payoff: right +521 / wrong -56 / net +465 pts; median per fire +128.40 (n=3)
- backtest best call: 2026-07-28 23:45 +372.3pts remaining (episode 501.5pts, major)
- backtest worst false alarm: 2026-07-28 23:45 -141.6pts adverse
- forward payoff: right +1713 / wrong -934 / net +779 pts; median per fire +15.20 (n=31)
- forward best call: 2026-12-10 01:48 +288.3pts remaining (episode 288.3pts)
- forward worst false alarm: 2026-11-05 17:12 -231.0pts adverse
- earliness (backtest): median 372.3 pts of move remaining at fire (n=1)

### H2 — 2 signals
*A failed probe beyond a prior extreme — an upthrust above or spring below that closes back inside — reverses against the probe.*
Grading: directional. Latest review: promote-candidate (recommendation).

**S0-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-3.1pp (59/320) · p-2.1pp cap156.4 net-3528/med-1.4 | ▼i-4.8pp (516/3110) · p+3.8pp cap120.7 net+7547/med+0.9 |
| london | ·i+1.3pp (16/59) · p-5.6pp cap106.7 net-313/med-30.0 | ▼i-2.5pp (158/721) · p+3.9pp cap104.4 net+1404/med+2.7 |
| overlap | (°▼i-4.8pp (1/32) · p-12.6pp cap193.4 net-742/med-38.1) | ▼i-4.0pp (19/307) · p+7.4pp cap177.8 net+6072/med+14.2 |
| ny_only | ▼i-9.1pp (7/71) · p+2.5pp cap234.9 net-3199/med-7.4 | ▼i-6.5pp (89/718) · p+5.6pp cap179.7 net-3342/med-6.0 |
| dead | ·i-0.1pp (9/48) · p+4.9pp cap284.2 net+874/med+2.4 | ▼i-4.6pp (67/410) · p+8.1pp cap101.3 net+1458/med-0.5 |
| asia | ·i-0.7pp (26/110) · p+0.2pp cap113.5 net-147/med+10.2 | ▼i-4.3pp (183/954) · p+2.6pp cap86.8 net+1955/med+3.8 |

- backtest payoff: right +13405 / wrong -16933 / net -3528 pts; median per fire -1.35 (n=320)
- backtest best call: 2026-07-30 07:00 +812.7pts remaining (episode 832.8pts, major)
- backtest worst false alarm: 2026-07-29 19:00 -719.1pts adverse
- forward payoff: right +119752 / wrong -112205 / net +7547 pts; median per fire +0.95 (n=3110)
- forward best call: 2026-11-09 11:21 +776.5pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-05 15:00 -746.0pts adverse
- earliness (backtest): median 111.3 pts of move remaining at fire (n=25)

**S1-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-2.6pp (42/222) · p-0.9pp cap140.3 net-1379/med-4.2 | ▼i-2.5pp (422/2230) · p+3.6pp cap123.0 net+4954/med+1.8 |
| london | ▲i+4.4pp (13/43) · p-0.8pp cap97.1 net-382/med-31.5 | ·i+0.2pp (127/517) · p+4.2pp cap105.2 net+1856/med+3.7 |
| overlap | (°▼i-7.9pp (0/20) · p-2.6pp cap185.1 net+164/med+49.0) | ▼i-3.7pp (15/230) · p+9.4pp cap167.6 net+5016/med+25.5 |
| ny_only | ▼i-10.7pp (4/48) · p-0.5pp cap194.2 net-1585/med-19.9 | ▼i-5.4pp (70/517) · p+6.8pp cap181.2 net-1158/med-4.9 |
| dead | ▲i+2.3pp (7/33) · p+0.3pp cap206.8 net+152/med-7.9 | ·i-1.9pp (53/279) · p+5.2pp cap100.1 net-930/med-2.1 |
| asia | ·i-1.2pp (18/78) · p+2.0pp cap106.9 net+272/med+15.2 | ·i-0.6pp (157/687) · p+0.7pp cap86.6 net+172/med+2.3 |

- backtest payoff: right +8973 / wrong -10352 / net -1379 pts; median per fire -4.15 (n=222)
- backtest best call: 2026-07-30 07:00 +812.7pts remaining (episode 832.8pts, major)
- backtest worst false alarm: 2026-07-29 19:16 -700.8pts adverse
- forward payoff: right +84527 / wrong -79573 / net +4954 pts; median per fire +1.80 (n=2230)
- forward best call: 2026-11-09 11:49 +808.1pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-05 15:00 -746.0pts adverse
- earliness (backtest): median 118.9 pts of move remaining at fire (n=23)

### H3 — 1 signal
*Repeated absorption — high effort with no result — at a price level precedes a breakout through that level.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H3** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-21.5pp (0/1) · p+77.9pp cap105.8 net+106/med+105.8) | ·i+0.6pp (9/41) · p+6.0pp cap140.1 net+86/med+0.6 |
| london | (°▼i-25.8pp (0/1) · p+69.0pp cap105.8 net+106/med+105.8) | (°▲i+8.9pp (2/6) · p+2.5pp cap116.6 net+133/med+50.2) |
| overlap | — | — |
| ny_only | — | (°▼i-18.9pp (0/4) · p-13.3pp cap— net-41/med+1.9) |
| dead | — | (°▼i-20.9pp (0/2) · p-13.4pp cap— net+7/med+3.6) |
| asia | — | ·i+0.6pp (7/29) · p+11.5pp cap154.9 net-14/med-1.1 |

- backtest payoff: right +106 / wrong +0 / net +106 pts; median per fire +105.80 (n=1)
- forward payoff: right +1744 / wrong -1659 / net +86 pts; median per fire +0.60 (n=41)
- forward best call: 2026-11-09 11:37 +811.2pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-24 00:12 -289.5pts adverse

### H4 — 1 signal
*In an established trend, a quiet (low-volume) pullback resolves with trend resumption.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H4** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | ▼i-4.7pp (10/60) · p+28.4pp cap56.1 net+845/med+17.3 |
| london | — | (°▼i-5.6pp (3/16) · p+25.4pp cap46.7 net+149/med+17.4) |
| overlap | — | (°▼i-10.2pp (0/11) · p+11.9pp cap96.1 net+240/med+48.3) |
| ny_only | — | ▲i+14.4pp (7/21) · p+39.1pp cap69.4 net+615/med+43.0 |
| dead | — | (°▼i-20.9pp (0/2) · p-13.4pp cap— net+8/med+3.8) |
| asia | — | (°▼i-23.5pp (0/10) · p+37.0pp cap39.2 net-168/med-8.4) |

- forward payoff: right +1804 / wrong -959 / net +845 pts; median per fire +17.30 (n=60)
- forward best call: 2026-10-06 12:24 +100.2pts remaining (episode 130.2pts, major)
- forward worst false alarm: 2026-10-06 14:36 -94.8pts adverse

### H5 — 1 signal
*A buying climax that extends far above its trend mean mean-reverts (climax-extension fade; registered short-side only).*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H5** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | (°▲i+11.9pp (1/3) · p+10.0pp cap325.6 net-111/med-37.9) |
| london | — | (°▼i-24.4pp (0/2) · p+19.2pp cap325.6 net-73/med-36.4) |
| overlap | — | — |
| ny_only | — | (°▲i+81.1pp (1/1) · p-13.3pp cap— net-38/med-37.9) |
| dead | — | — |
| asia | — | — |

- forward payoff: right +0 / wrong -111 / net -111 pts; median per fire -37.90 (n=3)
- forward best call: 2026-09-24 16:30 +75.4pts remaining (episode 189.0pts)
- forward worst false alarm: 2026-09-24 16:30 -113.6pts adverse

### H6 — 1 signal
*A wide-spread rejection bar at a session extreme (measured day-relative, volume-agnostic) reverses away from the extreme.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H6**: see the register entry (status there is authoritative).
- Question **Q2-H6**: see the register entry (status there is authoritative).
- Question **Q3-H6**: see the register entry (status there is authoritative).
**S0-H6** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+4.6pp (5/29) · p-8.2pp cap260.8 [cls 39.2%/12.6%i] net-232/med-11.8 | ▲i+3.8pp (105/583) · p+1.4pp cap120.7 [cls 37.2%/14.2%i] net-6019/med-9.5 |
| london | (°▲i+60.2pp (4/5) · p-38.3pp cap— [cls 38.3%/19.8%i] net-719/med-105.3) | ▲i+7.0pp (47/175) · p+6.2pp cap96.1 [cls 34.9%/19.9%i] net+77/med+2.4 |
| overlap | (°·i-1.8pp (1/20) · p-7.4pp cap263.9 [cls 47.4%/6.8%i] net+333/med+9.0) | ▲i+4.1pp (30/264) · p-1.9pp cap140.6 [cls 45.8%/7.3%i] net-6464/med-17.4 |
| ny_only | — | ▲i+3.9pp (5/38) · p+4.8pp cap201.9 [cls 26.8%/9.3%i] net-4/med-18.3 |
| dead | (°▼i-13.5pp (0/3) · p-23.8pp cap— [cls 23.8%/13.5%i] net+42/med+18.9) | (°▲i+12.8pp (5/18) · p-10.4pp cap85.1 [cls 27.1%/15.0%i] net-242/med-1.1) |
| asia | (°▼i-17.5pp (0/1) · p+74.7pp cap129.0 [cls 25.3%/17.5%i] net+112/med+111.8) | ▲i+2.2pp (18/88) · p-6.2pp cap100.3 [cls 31.2%/18.3%i] net+614/med-8.0 |

- backtest payoff: right +1875 / wrong -2108 / net -232 pts; median per fire -11.80 (n=29)
- backtest best call: 2026-08-03 11:04 +303.5pts remaining (episode 396.3pts, major)
- backtest worst false alarm: 2026-07-27 13:46 -514.5pts adverse
- forward payoff: right +24061 / wrong -30080 / net -6019 pts; median per fire -9.50 (n=583)
- forward best call: 2026-12-03 11:38 +659.3pts remaining (episode 721.8pts, major)
- forward worst false alarm: 2026-11-05 15:00 -746.0pts adverse
- earliness (backtest): median 78.8 pts of move remaining at fire (n=2)

### H7 — 1 signal
*Quiet decline at a session extreme is disguised accumulation: effortless (low-volume) weakness reverses UP once selling fails to attract participation (mirror: quiet advance at a high reverses down).*
Grading: directional + either-direction (dual). Latest review: keep-watching (recommendation).

- Question **Q1-H7**: see the register entry (status there is authoritative).
**S0-H7** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-5.5pp (8/50) · p-0.1pp cap169.0 net+77/med-7.8 | ▲i+2.1pp (136/578) · p+3.0pp cap116.7 net+5333/med+10.1 |
| london | (°·i-0.8pp (4/16) · p-6.0pp cap123.6 net-167/med-6.6) | ▲i+4.5pp (48/166) · p+2.3pp cap115.8 net+792/med+9.3 |
| overlap | (°▲i+4.6pp (1/8) · p+24.9pp cap183.1 net+464/med+8.3) | ▲i+3.4pp (11/81) · p+7.1pp cap203.6 net+2002/med+26.2 |
| ny_only | (°▲i+6.0pp (2/8) · p-13.0pp cap— net-76/med-18.5) | ▼i-4.8pp (11/78) · p+3.4pp cap108.6 net+412/med+10.0 |
| dead | (°·i+1.1pp (1/5) · p-11.8pp cap— net+53/med+23.0) | ▼i-9.8pp (3/27) · p-6.0pp cap128.7 net-247/med-7.3 |
| asia | (°▼i-24.3pp (0/13) · p-4.4pp cap142.4 net-196/med-24.5) | ▲i+4.4pp (63/226) · p-1.3pp cap82.6 net+2374/med+13.2 |

- backtest payoff: right +2351 / wrong -2274 / net +77 pts; median per fire -7.75 (n=50)
- backtest best call: 2026-07-29 09:26 +577.3pts remaining (episode 632.8pts, major)
- backtest worst false alarm: 2026-07-31 13:43 -365.8pts adverse
- forward payoff: right +23238 / wrong -17904 / net +5333 pts; median per fire +10.10 (n=578)
- forward best call: 2026-11-23 12:17 +1227.3pts remaining (episode 1227.3pts, major)
- forward worst false alarm: 2026-11-05 15:10 -623.7pts adverse
- earliness (backtest): median 308.2 pts of move remaining at fire (n=7)

**S0-H7 (either-dir)** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-10.7pp (15/50) · p+4.2pp cap46.5 | ▼i-5.8pp (199/578) · p+4.1pp cap66.4 |
| london | (°▲i+2.2pp (8/16) · p+0.1pp cap23.3) | ▼i-3.3pp (71/166) · p+0.9pp cap67.8 |
| overlap | (°▼i-3.3pp (1/8) · p+29.9pp cap118.7) | ▼i-3.7pp (13/81) · p+5.0pp cap146.3 |
| ny_only | (°·i+0.7pp (3/8) · p-13.0pp cap18.8) | ▼i-10.7pp (19/78) · p+6.8pp cap73.6 |
| dead | (°▼i-14.5pp (1/5) · p-22.7pp cap—) | ▼i-22.8pp (4/27) · p+14.8pp cap21.8 |
| asia | (°▼i-31.1pp (2/13) · p-0.9pp cap35.7) | ▼i-4.0pp (92/226) · p-4.4pp cap44.7 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-29 09:26 +577.3pts remaining (episode 632.8pts, major)
- backtest worst false alarm: 2026-07-29 02:54 -123.2pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-11-23 12:17 +1227.3pts remaining (episode 1227.3pts, major)
- forward worst false alarm: 2026-11-23 15:46 -217.7pts adverse
- earliness (backtest): median 170.9 pts of move remaining at fire (n=14)

### H8 — 1 signal
*Reversal-signature bar anatomy (upthrust/spring) predicts imminent range expansion irrespective of direction.*
Grading: either-direction. Latest review: keep-watching (recommendation).

**S0-H8** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-4.1pp (117/320) · p+1.6pp cap69.4 | ▼i-7.1pp (1030/3110) · p+4.0pp cap69.1 |
| london | ▼i-7.1pp (24/59) · p+4.9pp cap53.7 | ▼i-5.9pp (290/721) · p+2.1pp cap70.5 |
| overlap | (°▼i-9.6pp (2/32) · p-4.5pp cap69.4) | ▼i-4.7pp (46/307) · p+9.0pp cap104.9 |
| ny_only | ▼i-12.9pp (17/71) · p+18.2pp cap52.0 | ▼i-7.0pp (202/718) · p+8.5pp cap112.5 |
| dead | ▼i-3.3pp (15/48) · p+2.3pp cap133.9 | ▼i-5.9pp (130/410) · p+10.2pp cap70.5 |
| asia | ▲i+7.1pp (59/110) · p-3.9pp cap84.3 | ▼i-6.8pp (362/954) · p+3.2pp cap55.3 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-30 06:39 +793.0pts remaining (episode 832.8pts, major)
- backtest worst false alarm: 2026-07-29 19:48 -233.6pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-11-09 11:21 +776.5pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-05 16:23 -285.8pts adverse
- earliness (backtest): median 130.6 pts of move remaining at fire (n=31)

### H9 — 2 signals
*Persistent lower-TF directional pressure that recruits expanding participation at the parent timeframe precedes continuation beyond what the parent label alone predicts; pressure without participation expansion does not.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q2-H9**: see the register entry (status there is authoritative).
**S0-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+2.4pp (21/88) · p+0.6pp cap129.2 net+593/med-4.3 | ·i-1.2pp (222/1099) · p-1.2pp cap79.9 net+66/med-0.1 |
| london | (°▼i-25.8pp (0/9) · p+2.3pp cap76.3 net+410/med+11.6) | ▼i-2.4pp (47/214) · p+3.8pp cap81.2 net+134/med+0.1 |
| overlap | (°▼i-7.9pp (0/10) · p+12.4pp cap306.3 net+540/med+51.3) | ▲i+9.2pp (26/134) · p-16.4pp cap144.1 net-514/med+2.7 |
| ny_only | ▲i+29.0pp (12/25) · p-5.0pp cap125.7 net-148/med-7.0 | ▼i-3.2pp (47/299) · p+0.7pp cap78.5 net-2648/med-8.4 |
| dead | (°▲i+4.6pp (4/17) · p+17.6pp cap265.9 net+98/med-5.5) | ▼i-5.0pp (18/113) · p-2.8pp cap89.3 net+524/med-1.4 |
| asia | ▼i-5.8pp (5/27) · p-1.3pp cap78.6 net-307/med-10.2 | ·i+1.3pp (84/339) · p+4.1pp cap63.7 net+2571/med+4.2 |

- backtest payoff: right +3019 / wrong -2427 / net +593 pts; median per fire -4.35 (n=88)
- backtest best call: 2026-08-03 17:00 +141.6pts remaining (episode 135.0pts)
- backtest worst false alarm: 2026-07-29 18:45 -500.8pts adverse
- forward payoff: right +28182 / wrong -28116 / net +66 pts; median per fire -0.10 (n=1071)
- forward best call: 2026-11-20 09:30 +675.4pts remaining (episode 780.1pts, major)
- forward worst false alarm: 2026-11-05 14:25 -984.0pts adverse
- earliness (backtest): median 74.7 pts of move remaining at fire (n=6)

**S1-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-13.5pp (2/25) · p+5.9pp cap265.9 net-373/med+10.8 | ▼i-16.1pp (9/171) · p+0.7pp cap183.9 net+1831/med+7.0 |
| london | (°▼i-25.8pp (0/5) · p-31.0pp cap— net-57/med+2.3) | ▼i-9.7pp (5/34) · p-1.4pp cap114.2 net+145/med+6.6 |
| overlap | (°▼i-7.9pp (0/1) · p+62.4pp cap306.3 net+150/med+150.3) | (°▼i-10.2pp (0/18) · p-11.4pp cap281.5 net+94/med+14.7) |
| ny_only | (°▼i-19.0pp (0/3) · p-13.0pp cap— net-373/med+63.9) | ▼i-14.6pp (2/46) · p-2.4pp cap339.3 net-836/med-10.8 |
| dead | (°▼i-18.9pp (0/8) · p+50.7pp cap265.9 net+174/med+55.5) | ▼i-20.9pp (0/25) · p+10.6pp cap290.2 net+796/med+14.4 |
| asia | (°·i+0.7pp (2/8) · p-7.3pp cap78.6 net-267/med-8.6) | ▼i-19.3pp (2/48) · p+10.3pp cap177.4 net+1633/med+14.2 |

- backtest payoff: right +1181 / wrong -1554 / net -373 pts; median per fire +10.80 (n=25)
- backtest best call: 2026-07-30 03:00 +120.0pts remaining (episode 134.4pts)
- backtest worst false alarm: 2026-07-29 18:45 -500.8pts adverse
- forward payoff: right +8219 / wrong -6387 / net +1831 pts; median per fire +6.95 (n=166)
- forward best call: 2026-11-04 06:30 +459.9pts remaining (episode 436.5pts, major)
- forward worst false alarm: 2026-12-09 21:00 -475.2pts adverse
- earliness (backtest): median 120.0 pts of move remaining at fire (n=1)

### H10 — 1 signal
*In an established 1-minute trend, no-demand/no-supply prints in the trend's direction signal continuation.*
Grading: directional. Latest review: deprioritize (recommendation).

**S0-H10** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+0.8pp (39/175) · p-6.1pp cap92.8 net+2743/med+15.3 | ▼i-2.7pp (527/2825) · p-3.3pp cap75.0 net-3606/med-2.0 |
| london | (°▼i-12.5pp (2/15) · p-17.7pp cap46.2 net-356/med-1.7) | ·i-1.3pp (163/705) · p-2.4pp cap66.1 net-68/med-3.6 |
| overlap | (°▼i-7.9pp (0/18) · p-37.6pp cap— net+764/med+45.5) | ·i+1.1pp (35/310) · p-9.7pp cap127.9 net+2655/med-3.1 |
| ny_only | ·i+1.8pp (10/48) · p-6.8pp cap88.9 net+398/med+12.5 | ▲i+4.5pp (149/636) · p-0.9pp cap78.5 net-2287/med+4.7 |
| dead | (°▼i-6.4pp (2/16) · p+0.7pp cap254.7 net+551/med+8.9) | ▼i-9.8pp (33/296) · p-5.0pp cap62.3 net-226/med-0.1 |
| asia | ▲i+7.8pp (25/78) · p+7.1pp cap99.1 net+1385/med+15.6 | ▼i-6.8pp (147/878) · p-1.7pp cap58.3 net-3681/med-2.4 |

- backtest payoff: right +4792 / wrong -2049 / net +2743 pts; median per fire +15.30 (n=175)
- backtest best call: 2026-08-03 05:33 +168.5pts remaining (episode 160.7pts, major)
- backtest worst false alarm: 2026-07-27 12:56 -252.9pts adverse
- forward payoff: right +59778 / wrong -63384 / net -3606 pts; median per fire -2.00 (n=2823)
- forward best call: 2026-11-13 11:44 +699.1pts remaining (episode 736.9pts, major)
- forward worst false alarm: 2026-11-27 14:08 -410.0pts adverse
- earliness (backtest): median 78.8 pts of move remaining at fire (n=8)

### H11 — 2 signals
*Price entering a low-volume price zone traverses it faster than baseline; entering a high-volume node it stalls or reverses at above-baseline rates.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H11**: see the register entry (status there is authoritative).
- Question **Q2-H11**: see the register entry (status there is authoritative).
**S0-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-3.2pp (48/263) · p+2.2pp cap136.1 net+863/med+0.9 | ▼i-4.0pp (754/4334) · p+2.1pp cap102.2 net+7373/med-0.6 |
| london | ·i-1.6pp (22/91) · p-2.4pp cap113.7 net+264/med-3.9 | ▼i-3.4pp (271/1293) · p+4.9pp cap96.3 net+5352/med-0.7 |
| overlap | (°▼i-7.9pp (0/20) · p+2.4pp cap232.1 net-137/med-23.4) | ·i-0.8pp (43/458) · p+2.6pp cap145.9 net+1385/med+0.7 |
| ny_only | ▼i-12.1pp (2/29) · p+14.6pp cap229.4 net+826/med+77.1 | ▼i-5.2pp (111/810) · p+1.4pp cap155.9 net-1547/med-2.8 |
| dead | ·i-1.7pp (10/58) · p+10.6pp cap98.2 net+874/med-3.1 | ▼i-4.2pp (66/396) · p+0.2pp cap106.2 net+378/med-0.7 |
| asia | ▼i-2.8pp (14/65) · p-6.0pp cap112.5 net-964/med+3.6 | ▼i-4.4pp (263/1377) · p-1.1pp cap79.5 net+1806/med+0.2 |

- backtest payoff: right +10765 / wrong -9902 / net +863 pts; median per fire +0.90 (n=262)
- backtest best call: 2026-07-30 07:02 +741.2pts remaining (episode 832.8pts, major)
- backtest worst false alarm: 2026-07-29 13:50 -332.3pts adverse
- forward payoff: right +132796 / wrong -125423 / net +7373 pts; median per fire -0.60 (n=4332)
- forward best call: 2026-11-23 11:35 +1106.6pts remaining (episode 1227.3pts, major)
- forward worst false alarm: 2026-11-05 14:36 -875.2pts adverse
- earliness (backtest): median 176.0 pts of move remaining at fire (n=14)

**S1-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-7.7pp (24/174) · p+3.2pp cap137.5 net+293/med-14.1 | ▼i-3.1pp (692/3787) · p+2.4pp cap107.0 net+3996/med-0.2 |
| london | ·i+0.6pp (14/53) · p-2.7pp cap109.7 net-436/med-14.7 | ▼i-2.7pp (232/1070) · p-3.5pp cap106.7 net-3706/med-3.0 |
| overlap | (°·i-1.2pp (1/15) · p-10.9pp cap192.0 net-139/med-40.7) | ▼i-4.6pp (20/355) · p+5.3pp cap144.5 net+388/med+1.3 |
| ny_only | ▼i-19.0pp (0/39) · p+10.1pp cap558.0 net+1758/med-19.4 | ▼i-4.9pp (71/506) · p+5.5pp cap146.3 net+2036/med-0.7 |
| dead | (°▼i-2.2pp (2/12) · p-3.5pp cap141.6 net-253/med+3.9) | ▲i+5.1pp (108/416) · p+6.3pp cap88.8 net-37/med-1.2 |
| asia | ▼i-11.6pp (7/55) · p+7.5pp cap127.4 net-637/med-13.4 | ▼i-5.4pp (261/1440) · p+2.4pp cap93.5 net+5314/med+1.8 |

- backtest payoff: right +9792 / wrong -9499 / net +293 pts; median per fire -14.05 (n=174)
- backtest best call: 2026-07-29 09:17 +555.3pts remaining (episode 632.8pts, major)
- backtest worst false alarm: 2026-07-29 19:07 -730.3pts adverse
- forward payoff: right +127974 / wrong -123978 / net +3996 pts; median per fire -0.25 (n=3786)
- forward best call: 2026-11-05 11:12 +1677.5pts remaining (episode 1706.4pts, major)
- forward worst false alarm: 2026-11-05 14:11 -924.4pts adverse
- earliness (backtest): median 113.5 pts of move remaining at fire (n=11)

### H12 — 1 signal
*A zone showing repeated visits with elevated volume, diminishing range-per-unit-volume, and drying pullback volume precedes a directional move away from the zone in the absorber's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H12** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H13 — 1 signal
*After price breaks out of the session value area on declining volume and reclaims it on expanding volume, it continues toward the far side of the value area.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H13** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-21.5pp (0/1) · p+77.9pp cap95.7 net+93/med+93.0) | ·i+0.3pp (5/23) · p-1.6pp cap119.0 net-20/med-23.5 |
| london | (°▼i-25.8pp (0/1) · p+69.0pp cap95.7 net+93/med+93.0) | (°▼i-24.4pp (0/3) · p+2.5pp cap119.0 net+25/med-42.8) |
| overlap | — | (°▼i-10.2pp (0/3) · p-33.6pp cap— net-53/med-24.2) |
| ny_only | — | (°▼i-18.9pp (0/3) · p-13.3pp cap— net-100/med-37.2) |
| dead | — | (°▲i+29.1pp (2/4) · p+11.6pp cap29.4 net-224/med-41.0) |
| asia | — | (°▲i+6.5pp (3/10) · p+7.0pp cap226.6 net+331/med+13.9) |

- backtest payoff: right +93 / wrong +0 / net +93 pts; median per fire +93.00 (n=1)
- forward payoff: right +641 / wrong -661 / net -20 pts; median per fire -23.50 (n=23)
- forward best call: 2026-10-19 00:30 +163.4pts remaining (episode 171.8pts, major)
- forward worst false alarm: 2026-12-15 23:28 -172.3pts adverse

### H14 — 1 signal
*Counter-trend No Demand / No Supply prints in an established trend mark absorption and precede trend continuation.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H14** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+1.3pp (38/167) · p-13.1pp cap66.9 net-692/med+6.9 | ▼i-3.0pp (505/2740) · p-2.2pp cap80.8 net+3167/med-0.8 |
| london | ▼i-10.4pp (4/26) · p-19.5pp cap41.8 net-1762/med-17.1 | ▼i-2.4pp (145/660) · p-4.3pp cap74.6 net-378/med-6.9 |
| overlap | (°▼i-7.9pp (0/17) · p-37.6pp cap— net+433/med+24.0) | ▼i-4.0pp (18/291) · p-5.1pp cap124.7 net+4628/med+11.7 |
| ny_only | ▲i+14.3pp (17/51) · p-13.0pp cap— net+410/med+13.6 | ▲i+6.2pp (155/618) · p-1.2pp cap85.5 net-737/med+7.5 |
| dead | (°▼i-7.8pp (2/18) · p-11.8pp cap— net-56/med+4.5) | ▼i-6.9pp (41/292) · p-1.8pp cap77.2 net-704/med-2.3 |
| asia | ▲i+3.0pp (15/55) · p+2.0pp cap76.0 net+282/med+6.6 | ▼i-6.9pp (146/879) · p+0.9pp cap60.2 net+358/med-0.7 |

- backtest payoff: right +2905 / wrong -3598 / net -692 pts; median per fire +6.90 (n=167)
- backtest best call: 2026-08-03 05:34 +164.0pts remaining (episode 160.7pts, major)
- backtest worst false alarm: 2026-07-27 12:59 -334.6pts adverse
- forward payoff: right +64539 / wrong -61371 / net +3167 pts; median per fire -0.80 (n=2737)
- forward best call: 2026-12-17 12:32 +552.6pts remaining (episode 626.1pts, major)
- forward worst false alarm: 2026-11-04 14:13 -510.0pts adverse
- earliness (backtest): median 106.9 pts of move remaining at fire (n=11)

### H15 — 1 signal
*A range sweep followed by aggressive traversal to the opposite boundary continues toward the range's volume center.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H15** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H16 — 1 signal
*The opening session's direction predicts the closing session's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H16** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-11.5pp (1/10) · p+27.9pp cap121.0 net+274/med+0.1) | ▼i-13.0pp (8/95) · p+4.1pp cap109.5 net+294/med-10.4 |
| london | — | — |
| overlap | — | — |
| ny_only | (°▼i-9.0pp (1/10) · p+37.0pp cap121.0 net+274/med+0.1) | ▼i-10.5pp (8/95) · p+14.1pp cap109.5 net+294/med-10.4 |
| dead | — | — |
| asia | — | — |

- backtest payoff: right +666 / wrong -392 / net +274 pts; median per fire +0.05 (n=10)
- backtest best call: 2026-08-03 19:30 +30.1pts remaining (episode 61.6pts)
- backtest worst false alarm: 2026-07-23 19:30 -188.1pts adverse
- forward payoff: right +3057 / wrong -2763 / net +294 pts; median per fire -10.40 (n=95)
- forward best call: 2026-10-22 19:30 +118.1pts remaining (episode 118.1pts)
- forward worst false alarm: 2026-12-14 20:30 -211.0pts adverse
- earliness (backtest): median 30.1 pts of move remaining at fire (n=1)

### H17 — 1 signal
*A climax reversal signal followed by absorption within five bars — effort meeting a quiet counter-party — marks a genuine exhaustion turn: the two-chapter story (exhaustion needs absorption to become reversal).*
Grading: directional. Latest review: rows (recommendation).

**S0-H17** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-8.2pp (2/15) · p+17.9pp cap166.0 net+681/med+10.2) | ·i-0.8pp (58/282) · p+7.6pp cap111.6 net+3476/med+6.9 |
| london | (°▼i-5.8pp (1/5) · p+9.0pp cap125.1 net-18/med-23.3) | ·i-0.4pp (25/104) · p+2.9pp cap96.3 net-488/med-1.4 |
| overlap | — | (°▲i+5.2pp (2/13) · p-10.5pp cap120.5 net-49/med-50.9) |
| ny_only | — | ▼i-15.3pp (2/56) · p+17.1pp cap175.3 net+2416/med+24.0 |
| dead | (°·i+1.1pp (1/5) · p+8.2pp cap360.0 net+282/med+13.9) | ▲i+6.2pp (13/48) · p+9.5pp cap99.0 net+110/med-0.3 |
| asia | (°▼i-24.3pp (0/5) · p+40.2pp cap172.4 net+417/med+120.1) | ▲i+2.7pp (16/61) · p+11.4pp cap113.3 net+1485/med+22.5 |

- backtest payoff: right +958 / wrong -277 / net +681 pts; median per fire +10.20 (n=15)
- backtest best call: 2026-07-29 23:42 +191.5pts remaining (episode 157.1pts)
- backtest worst false alarm: 2026-07-28 07:57 -96.5pts adverse
- forward payoff: right +11477 / wrong -8002 / net +3476 pts; median per fire +6.90 (n=281)
- forward best call: 2026-12-03 11:35 +596.2pts remaining (episode 721.8pts, major)
- forward worst false alarm: 2026-11-04 00:40 -315.0pts adverse
- earliness (backtest): median 150.3 pts of move remaining at fire (n=2)

### H18 — 1 signal
*A gap-traversal signal followed by a same-direction effortless print within five bars — travel meeting no opposition — continues: the map says vacuum, the tape confirms no resistance.*
Grading: directional. Latest review: rows (recommendation).

**S0-H18** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-7.7pp (8/58) · p-8.3pp cap127.3 net-1784/med-23.8 | ▼i-7.0pp (97/673) · p+2.9pp cap115.7 net+3408/med-0.6 |
| london | ▲i+3.4pp (7/24) · p-22.7pp cap111.1 net-559/med-16.3 | ▼i-7.0pp (38/218) · p+3.1pp cap109.9 net+1584/med+2.1 |
| overlap | (°▼i-7.9pp (0/6) · p+29.1pp cap141.5 net-621/med-85.3) | ·i-1.7pp (7/82) · p+11.5pp cap168.3 net+1750/med+17.2 |
| ny_only | (°▼i-19.0pp (0/3) · p-13.0pp cap— net-88/med-59.0) | ▼i-3.0pp (17/107) · p-0.2pp cap138.5 net+434/med-0.7 |
| dead | (°▼i-18.9pp (0/7) · p+2.5pp cap62.0 net-92/med-3.5) | ▼i-15.3pp (3/54) · p-4.1pp cap167.1 net+490/med-1.3 |
| asia | (°▼i-18.7pp (1/18) · p-14.2pp cap140.0 net-424/med-20.4) | ▼i-8.4pp (32/212) · p-1.3pp cap89.6 net-851/med-3.2 |

- backtest payoff: right +1006 / wrong -2790 / net -1784 pts; median per fire -23.75 (n=58)
- backtest best call: 2026-07-31 10:15 +476.0pts remaining (episode 521.8pts, major)
- backtest worst false alarm: 2026-07-29 13:54 -255.0pts adverse
- forward payoff: right +23742 / wrong -20334 / net +3408 pts; median per fire -0.55 (n=672)
- forward best call: 2026-11-23 11:40 +1114.3pts remaining (episode 1227.3pts, major)
- forward worst false alarm: 2026-11-19 15:04 -631.1pts adverse
- earliness (backtest): median 155.6 pts of move remaining at fire (n=5)

### H19 — 1 signal
*A probe-failure reversal signal followed by continued wide-loud effort in the anchor bar's own close direction within five bars is NOT the start of the claimed reversal — a SUPPRESSION/FADE configuration, and it says so.*
Grading: directional. Latest review: rows (recommendation).

- Question **Q1-H19**: see the register entry (status there is authoritative).
**S0-H19** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-1.9pp (40/204) · p+0.9pp cap180.0 net+1513/med+6.5 | ▼i-2.3pp (404/2115) · p-0.1pp cap123.0 net-10266/med-3.0 |
| london | ▼i-15.3pp (4/38) · p-2.1pp cap98.9 net-152/med+12.8 | ▼i-3.7pp (95/458) · p-3.1pp cap107.9 net-3127/med-5.8 |
| overlap | (°▼i-7.9pp (0/20) · p+2.4pp cap185.4 net+387/med+17.1) | ·i+0.4pp (24/227) · p+2.1pp cap162.3 net-5376/med-6.0 |
| ny_only | ▼i-4.7pp (7/49) · p+25.8pp cap260.5 net+2978/med+38.3 | ·i+0.2pp (106/554) · p+4.8pp cap202.4 net+1904/med+1.2 |
| dead | ·i-1.8pp (6/35) · p-6.1pp cap263.2 net-1043/med+14.8 | ▼i-2.5pp (49/267) · p+1.2pp cap91.3 net-1025/med-1.8 |
| asia | ▲i+12.8pp (23/62) · p-8.5pp cap147.6 net-656/med-11.6 | ▼i-2.2pp (130/609) · p+0.6pp cap93.2 net-2642/med-3.2 |

- backtest payoff: right +10830 / wrong -9317 / net +1513 pts; median per fire +6.45 (n=204)
- backtest best call: 2026-07-30 06:41 +804.0pts remaining (episode 832.8pts, major)
- backtest worst false alarm: 2026-07-29 19:16 -700.8pts adverse
- forward payoff: right +77965 / wrong -88230 / net -10266 pts; median per fire -3.00 (n=2114)
- forward best call: 2026-11-09 11:23 +815.6pts remaining (episode 807.2pts, major)
- forward worst false alarm: 2026-11-05 14:52 -759.4pts adverse
- earliness (backtest): median 103.0 pts of move remaining at fire (n=16)

### H20 — 1 signal
*A wide-bar close-through of a session extreme (the same conditioned wide-bar class the retest anchor fires on; resolution = the close beyond the level, not a rejection back inside) initiates continuation in the break direction.*
Grading: directional. Latest review: rows (recommendation).

**S0-H20** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-10.4pp (1/46) · p+8.6pp cap277.1 [cls 39.2%/12.6%i] net+1398/med+2.9 | ▼i-9.9pp (27/632) · p+1.4pp cap126.4 [cls 37.2%/14.2%i] net+6258/med+5.8 |
| london | (°▲i+13.5pp (1/3) · p-38.3pp cap— [cls 38.3%/19.8%i] net-182/med-90.2) | ▼i-13.5pp (11/173) · p-2.0pp cap78.0 [cls 34.9%/19.9%i] net+624/med+1.5 |
| overlap | (°▼i-6.8pp (0/34) · p+17.3pp cap277.1 [cls 47.4%/6.8%i] net+1975/med+63.9) | ▼i-6.4pp (2/217) · p+4.0pp cap162.4 [cls 45.8%/7.3%i] net+7019/med+25.8 |
| ny_only | (°▼i-6.9pp (0/2) · p-32.6pp cap— [cls 32.6%/6.9%i] net+16/med+7.9) | ·i-0.7pp (5/58) · p-4.4pp cap141.1 [cls 26.8%/9.3%i] net-338/med+0.0 |
| dead | (°▼i-13.5pp (0/4) · p-23.8pp cap— [cls 23.8%/13.5%i] net-155/med-45.4) | ▼i-5.6pp (3/32) · p-8.3pp cap105.4 [cls 27.1%/15.0%i] net-1561/med-18.7 |
| asia | (°▼i-17.5pp (0/3) · p-25.3pp cap— [cls 25.3%/17.5%i] net-256/med-75.9) | ▼i-14.4pp (6/152) · p+8.3pp cap74.5 [cls 31.2%/18.3%i] net+514/med+5.8 |

- backtest payoff: right +3786 / wrong -2388 / net +1398 pts; median per fire +2.90 (n=46)
- backtest best call: 2026-07-31 09:07 +2.0pts remaining (episode 98.0pts)
- backtest worst false alarm: 2026-07-31 13:34 -574.3pts adverse
- forward payoff: right +27586 / wrong -21328 / net +6258 pts; median per fire +5.80 (n=632)
- forward best call: 2026-11-20 09:32 +626.6pts remaining (episode 780.1pts, major)
- forward worst false alarm: 2026-12-09 21:01 -570.9pts adverse
- earliness (backtest): median 2.0 pts of move remaining at fire (n=1)


---

# us30 (us30fut) — CANONICAL

Store span (1M, close ts): 2026-07-19 22:02:00+00:00 → 2026-12-24 18:14:00+00:00. Volume type: real futures volume (register 40 first-sync sanity; canonical verdict at this instrument's validation evening).

## Summary Matrix (page 1)

Engine `7cc2a8636` — OBSERVATIONAL signal scoreboard - move-detection, not trading; no fills exist here by construction; never validation (docs/hypothesis_lifecycle.md stage 4)

**Review labels are RECOMMENDATIONS — none actioned, review pending operator familiarity.** Cells: marker + precision LIFT vs that context's OWN chance rate, (hits/fires), payoff net/median points (directional rows; either-direction rows have no payoff by construction). ▲/▼ = beyond ±2pp of chance, · = within. (°…) = small-n (fires<20 or episodes<10): dimmed, excluded from any future label arithmetic. Read READING_GUIDE.md first; full detail in hypothesis_performance.json.

| H | label | backtest whole | backtest london | forward whole | forward london |
|---|---|---|---|---|---|
| *context* | | 106 ep; chance 24.1%dir/44.9%either | 34 ep; chance 37.0%dir/67.0%either | 949 ep; chance 24.7%dir/46.4%either | 274 ep; chance 36.2%dir/66.6%either |
| S0-H1 | keep-watching | ▲i+2.0pp (11/49) · p+10.6pp cap154.0 net-83/med-8.0 | (°▲i+12.5pp (6/17) · p-1.7pp cap104.0 net-113/med-17.5) | ▲i+2.5pp (229/967) · p+4.8pp cap112.5 net-459/med+3.0 | ▲i+3.9pp (87/324) · p-2.6pp cap116.5 net-3331/med-8.8 |
| S1-H1 | keep-watching | (°▼i-20.4pp (0/2) · p-24.1pp cap— net-18/med-9.2) | (°▼i-22.8pp (0/1) · p-37.0pp cap— net-50/med-50.0) | ▲i+13.3pp (29/84) · p+5.1pp cap118.0 net-1176/med-25.1 | ▲i+15.2pp (13/34) · p-9.7pp cap125.1 net-1168/med-60.0 |
| S0-H2 | promote-candidate | ▼i-4.7pp (44/281) · p+2.6pp cap131.9 net-2432/med-4.0 | ·i+1.4pp (15/62) · p-1.5pp cap116.2 net-337/med-20.0 | ▼i-4.9pp (599/3681) · p+2.2pp cap128.0 net+26627/med+3.5 | ▼i-5.7pp (153/883) · p+3.4pp cap130.5 net+5987/med+3.5 |
| S1-H2 | promote-candidate | ▼i-3.1pp (38/220) · p+4.1pp cap133.2 net-505/med-2.8 | ▲i+3.2pp (13/50) · p+1.0pp cap119.0 net-218/med-18.0 | ▼i-3.0pp (487/2673) · p+1.4pp cap122.2 net+2639/med+1.2 | ▼i-2.2pp (129/620) · p+2.0pp cap129.0 net+1061/med-0.5 |
| S0-H3 | keep-watching | (°▲i+4.6pp (1/4) · p+0.9pp cap81.0 net+59/med+13.2) | (°▲i+27.2pp (1/2) · p-37.0pp cap— net-22/med-11.0) | ·i-1.2pp (12/60) · p+17.0pp cap102.0 net+1453/med+6.5 | ▲i+2.0pp (5/20) · p+8.8pp cap114.5 net+258/med+6.8 |
| S0-H4 | keep-watching | (°▲i+18.1pp (5/13) · p+14.4pp cap83.0 net+194/med+15.0) | (°▼i-22.8pp (0/7) · p+34.4pp cap83.0 net+392/med+71.0) | (°▲i+18.8pp (2/5) · p-4.7pp cap192.5 net+436/med+69.0) | — |
| S0-H5 | keep-watching | (°▼i-20.4pp (0/1) · p-24.1pp cap— net-135/med-135.0) | (°▼i-22.8pp (0/1) · p-37.0pp cap— net-135/med-135.0) | (°▼i-21.2pp (0/5) · p+55.3pp cap179.5 net-15/med+27.0) | (°▼i-23.0pp (0/4) · p+38.8pp cap215.0 net-42/med+28.2) |
| S0-H6 | keep-watching | ▼i-8.5pp (3/52) · p-19.9pp cap164.5 [cls 41.1%/14.3%i] net-1151/med-25.2 | ▼i-5.8pp (3/24) · p-29.3pp cap164.5 [cls 41.8%/18.3%i] net-664/med-30.0 | ▲i+2.1pp (113/721) · p+0.8pp cap140.0 [cls 40.9%/13.6%i] net-4166/med-2.1 | ·i+1.6pp (61/324) · p+0.4pp cap120.0 [cls 41.0%/17.2%i] net-580/med-6.0 |
| S0-H7 | keep-watching | ▲i+11.3pp (13/41) · p-2.1pp cap111.0 net+205/med-9.0 | (°▲i+21.0pp (7/16) · p-5.8pp cap111.0 net-161/med-7.0) | ▲i+2.8pp (120/500) · p+0.9pp cap103.0 net-1697/med+3.0 | ·i+0.1pp (36/156) · p-5.4pp cap132.8 net-2698/med-22.8 |
| S0-H7 (either-dir) | keep-watching | ▲i+5.9pp (18/41) · p-3.4pp cap66.5 | (°·i+1.4pp (7/16) · p+1.8pp cap60.5) | ▼i-6.4pp (166/500) · p+5.6pp cap44.8 | ▼i-11.6pp (50/156) · p+2.0pp cap44.5 |
| S0-H8 | keep-watching | ▼i-11.3pp (75/281) · p+8.1pp cap74.5 | ▼i-3.7pp (24/62) · p+8.8pp cap54.0 | ▼i-5.8pp (1243/3681) · p+0.5pp cap68.0 | ▼i-6.3pp (330/883) · p-0.3pp cap84.0 |
| S0-H9 | keep-watching | ▼i-10.4pp (4/40) · p-1.6pp cap66.0 net-353/med-14.7 | (°▲i+10.5pp (1/3) · p-3.7pp cap52.0 net-198/med-61.5) | ▲i+4.2pp (255/1004) · p-4.3pp cap87.0 net-1603/med-0.4 | ▲i+8.6pp (80/253) · p-3.0pp cap89.9 net-1830/med+4.9 |
| S1-H9 | keep-watching | (°▼i-9.3pp (1/9) · p-1.9pp cap273.0 net+460/med+1.5) | (°▲i+77.2pp (1/1) · p-37.0pp cap— net-38/med-38.0) | ▼i-16.3pp (8/163) · p-2.0pp cap150.5 net+60/med+8.0 | ▼i-12.6pp (5/48) · p-5.0pp cap145.5 net-520/med-2.7 |
| S0-H10 | deprioritize | ·i-0.9pp (30/154) · p-0.1pp cap71.0 net+1774/med+11.0 | ▼i-17.8pp (2/40) · p+3.0pp cap116.0 net+1480/med+27.5 | ▼i-2.0pp (642/3345) · p-3.1pp cap80.0 net-2104/med-1.0 | ▼i-2.6pp (180/882) · p-2.5pp cap98.5 net-3490/med-6.0 |
| S0-H11 | keep-watching | ·i-0.8pp (81/413) · p+3.0pp cap98.0 net+1254/med+3.0 | ▼i-7.5pp (25/163) · p-0.2pp cap91.2 net-404/med+5.0 | ▼i-3.6pp (707/4006) · p+0.8pp cap105.5 net+19013/med+1.9 | ▼i-5.1pp (215/1201) · p+3.3pp cap112.5 net+10171/med+7.0 |
| S1-H11 | keep-watching | ▲i+4.5pp (47/189) · p+0.8pp cap167.0 net+1560/med+0.5 | (°▼i-13.7pp (1/11) · p+8.5pp cap194.5 net+136/med-24.5) | ▼i-3.9pp (779/4510) · p+3.7pp cap100.2 net+7630/med+1.0 | ▼i-4.9pp (305/1683) · p+2.4pp cap106.8 net+11816/med+7.5 |
| S0-H12 | keep-watching | — | — | (°▼i-21.2pp (0/1) · p-24.7pp cap— net+20/med+19.9) | (°▼i-23.0pp (0/1) · p-36.2pp cap— net+20/med+19.9) |
| S0-H13 | keep-watching | (°▲i+79.6pp (1/1) · p-24.1pp cap— net-206/med-206.0) | (°▲i+77.2pp (1/1) · p-37.0pp cap— net-206/med-206.0) | ▼i-11.8pp (3/32) · p+6.5pp cap147.5 net-146/med-1.2 | (°▼i-15.9pp (1/14) · p+6.7pp cap136.7 net+324/med+10.5) |
| S0-H14 | keep-watching | ▲i+4.6pp (37/148) · p+3.6pp cap72.5 net+2606/med+12.5 | ▼i-16.4pp (3/47) · p+11.9pp cap106.0 net+1414/med+12.5 | ▼i-2.4pp (589/3132) · p-1.9pp cap83.0 net+1068/med-1.0 | ▼i-2.3pp (176/849) · p-1.2pp cap96.5 net-3361/med-5.1 |
| S0-H15 | keep-watching | — | — | — | — |
| S0-H16 | keep-watching | (°▼i-20.4pp (0/10) · p+25.9pp cap100.0 net+522/med+37.5) | — | ▼i-11.7pp (9/95) · p-3.6pp cap116.2 net+760/med+2.0 | — |
| S0-H17 | rows | ▲i+2.7pp (6/26) · p+2.8pp cap119.5 net-167/med-10.5 | (°▲i+17.2pp (4/10) · p-7.0pp cap157.5 net+113/med+12.2) | ▲i+4.2pp (125/493) · p+1.1pp cap97.0 net-68/med+1.5 | ▲i+5.7pp (48/167) · p-6.3pp cap128.0 net-1020/med-16.5 |
| S0-H18 | rows | ·i+0.5pp (14/67) · p+2.8pp cap102.5 net+355/med+2.5 | ▼i-4.9pp (5/28) · p+2.3pp cap87.5 net+681/med+46.2 | ▼i-6.4pp (88/595) · p-0.2pp cap117.7 net+858/med+0.8 | ▼i-9.7pp (24/181) · p+1.9pp cap109.5 net-726/med+3.0 |
| S0-H19 | rows | ▼i-10.5pp (17/172) · p+10.2pp cap130.0 net+2236/med+3.2 | ▼i-4.0pp (6/32) · p+6.8pp cap135.5 net+708/med+34.0 | ·i-1.8pp (482/2485) · p-2.0pp cap128.2 net-21684/med-6.0 | ·i+0.7pp (129/544) · p-4.4pp cap129.0 net-4550/med-4.0 |
| S0-H20 | rows | ▼i-10.9pp (2/58) · p-13.5pp cap111.8 [cls 41.1%/14.3%i] net+27/med+18.2 | ▼i-12.9pp (2/37) · p-17.5pp cap87.5 [cls 41.8%/18.3%i] net-532/med+4.5 | ▼i-10.9pp (19/700) · p+2.1pp cap146.0 [cls 40.9%/13.6%i] net+4787/med+2.2 | ▼i-14.4pp (9/320) · p+5.9pp cap119.5 [cls 41.0%/17.2%i] net+705/med+10.6 |
| **union coverage** | | 42.5% (45/106) | 41.2% (14/34) | 88.3% (838/949) | 90.9% (249/274) |

Not graded:  — see register entries.

## Hypothesis Cards (page 2)

### H1 — 2 signals
*A climactic bar — extreme volume on a wide spread late in an extended move — marks exhaustion, and price then reverses against the climax direction.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H1**: see the register entry (status there is authoritative).
**S0-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+2.0pp (11/49) · p+10.6pp cap154.0 net-83/med-8.0 | ▲i+2.5pp (229/967) · p+4.8pp cap112.5 net-459/med+3.0 |
| london | (°▲i+12.5pp (6/17) · p-1.7pp cap104.0 net-113/med-17.5) | ▲i+3.9pp (87/324) · p-2.6pp cap116.5 net-3331/med-8.8 |
| overlap | — | ·i+1.8pp (4/36) · p-9.9pp cap201.2 net-1190/med-25.8 |
| ny_only | (°▼i-3.8pp (2/13) · p+40.3pp cap253.5 net-62/med-15.5) | ·i+0.4pp (36/194) · p+14.1pp cap207.8 net+2938/med+12.8 |
| dead | (°▲i+28.2pp (3/7) · p-7.3pp cap— net-157/med-8.0) | ·i+1.6pp (25/120) · p+10.7pp cap85.3 net-193/med+0.5 |
| asia | (°▼i-24.6pp (0/12) · p+9.4pp cap91.2 net+248/med+27.0) | ·i+0.9pp (77/293) · p+6.7pp cap77.2 net+1317/med+5.5 |

- backtest payoff: right +1958 / wrong -2041 / net -83 pts; median per fire -8.00 (n=49)
- backtest best call: 2026-07-29 16:24 +398.0pts remaining (episode 602.0pts, major)
- backtest worst false alarm: 2026-07-29 19:22 -450.0pts adverse
- forward payoff: right +37113 / wrong -37572 / net -459 pts; median per fire +3.00 (n=967)
- forward best call: 2026-11-04 03:01 +2020.5pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-09-16 18:27 -808.1pts adverse
- earliness (backtest): median 128.0 pts of move remaining at fire (n=10)

**S1-H1** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-20.4pp (0/2) · p-24.1pp cap— net-18/med-9.2) | ▲i+13.3pp (29/84) · p+5.1pp cap118.0 net-1176/med-25.1 |
| london | (°▼i-22.8pp (0/1) · p-37.0pp cap— net-50/med-50.0) | ▲i+15.2pp (13/34) · p-9.7pp cap125.1 net-1168/med-60.0 |
| overlap | — | (°▲i+40.7pp (3/6) · p+1.2pp cap257.0 net-380/med-77.8) |
| ny_only | — | (°·i+1.8pp (2/10) · p+27.3pp cap202.0 net+281/med+7.0) |
| dead | — | (°▼i-9.2pp (1/10) · p+22.4pp cap59.5 net-267/med+23.2) |
| asia | (°▼i-24.6pp (0/1) · p-23.9pp cap— net+32/med+31.5) | ▲i+16.3pp (10/24) · p+3.8pp cap80.5 net+356/med+10.0 |

- backtest payoff: right +32 / wrong -50 / net -18 pts; median per fire -9.25 (n=2)
- backtest worst false alarm: 2026-07-29 12:17 -67.0pts adverse
- forward payoff: right +3009 / wrong -4186 / net -1176 pts; median per fire -25.05 (n=84)
- forward best call: 2026-09-03 09:59 +663.5pts remaining (episode 664.0pts, major)
- forward worst false alarm: 2026-11-20 14:26 -438.0pts adverse

### H2 — 2 signals
*A failed probe beyond a prior extreme — an upthrust above or spring below that closes back inside — reverses against the probe.*
Grading: directional. Latest review: promote-candidate (recommendation).

**S0-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-4.7pp (44/281) · p+2.6pp cap131.9 net-2432/med-4.0 | ▼i-4.9pp (599/3681) · p+2.2pp cap128.0 net+26627/med+3.5 |
| london | ·i+1.4pp (15/62) · p-1.5pp cap116.2 net-337/med-20.0 | ▼i-5.7pp (153/883) · p+3.4pp cap130.5 net+5987/med+3.5 |
| overlap | (°▼i-9.1pp (0/22) · p+12.4pp cap150.2 net-1080/med-77.8) | ▼i-4.3pp (15/299) · p+3.0pp cap224.5 net+7327/med+22.0 |
| ny_only | ▼i-14.2pp (3/60) · p+21.5pp cap239.5 net-1257/med-11.1 | ▼i-6.4pp (86/730) · p+5.5pp cap214.9 net+3220/med-1.2 |
| dead | ·i-0.1pp (6/41) · p+2.5pp cap100.8 net-18/med-2.6 | ▼i-4.1pp (73/483) · p+1.7pp cap83.0 net+3656/med+4.2 |
| asia | ▼i-3.8pp (20/96) · p-5.1pp cap82.5 net+261/med+1.2 | ▼i-4.2pp (272/1286) · p+2.5pp cap82.0 net+6438/med+4.0 |

- backtest payoff: right +10496 / wrong -12928 / net -2432 pts; median per fire -4.00 (n=281)
- backtest best call: 2026-07-29 10:42 +781.0pts remaining (episode 752.0pts, major)
- backtest worst false alarm: 2026-07-29 18:55 -695.0pts adverse
- forward payoff: right +157849 / wrong -131222 / net +26627 pts; median per fire +3.55 (n=3678)
- forward best call: 2026-11-04 02:58 +1969.0pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-11-05 14:37 -1106.0pts adverse
- earliness (backtest): median 106.0 pts of move remaining at fire (n=25)

**S1-H2** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-3.1pp (38/220) · p+4.1pp cap133.2 net-505/med-2.8 | ▼i-3.0pp (487/2673) · p+1.4pp cap122.2 net+2639/med+1.2 |
| london | ▲i+3.2pp (13/50) · p+1.0pp cap119.0 net-218/med-18.0 | ▼i-2.2pp (129/620) · p+2.0pp cap129.0 net+1061/med-0.5 |
| overlap | (°▼i-9.1pp (0/17) · p+8.1pp cap120.5 net-983/med-92.0) | ▼i-2.7pp (14/213) · p-3.5pp cap205.0 net-3370/med+6.0 |
| ny_only | ▼i-14.3pp (2/41) · p+30.4pp cap249.0 net+169/med-15.0 | ▼i-5.0pp (69/523) · p+4.9pp cap210.5 net-1607/med-3.5 |
| dead | ▲i+4.7pp (6/31) · p+2.4pp cap99.5 net-162/med-5.0 | ▼i-5.0pp (49/346) · p+1.1pp cap89.0 net+1815/med+0.5 |
| asia | ▼i-3.6pp (17/81) · p-5.4pp cap83.0 net+689/med+6.0 | ▼i-2.1pp (226/971) · p+3.2pp cap81.8 net+4739/med+4.5 |

- backtest payoff: right +8589 / wrong -9094 / net -505 pts; median per fire -2.80 (n=220)
- backtest best call: 2026-07-29 10:42 +781.0pts remaining (episode 752.0pts, major)
- backtest worst false alarm: 2026-07-29 18:55 -695.0pts adverse
- forward payoff: right +102454 / wrong -99816 / net +2639 pts; median per fire +1.25 (n=2670)
- forward best call: 2026-11-04 02:58 +1969.0pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-11-05 14:37 -1106.0pts adverse
- earliness (backtest): median 106.0 pts of move remaining at fire (n=23)

### H3 — 1 signal
*Repeated absorption — high effort with no result — at a price level precedes a breakout through that level.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H3** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+4.6pp (1/4) · p+0.9pp cap81.0 net+59/med+13.2) | ·i-1.2pp (12/60) · p+17.0pp cap102.0 net+1453/med+6.5 |
| london | (°▲i+27.2pp (1/2) · p-37.0pp cap— net-22/med-11.0) | ▲i+2.0pp (5/20) · p+8.8pp cap114.5 net+258/med+6.8 |
| overlap | — | (°▼i-9.3pp (0/5) · p+47.9pp cap200.0 net+759/med+155.5) |
| ny_only | — | (°·i-1.5pp (1/6) · p+37.3pp cap165.5 net+418/med+49.2) |
| dead | — | (°▼i-19.2pp (0/3) · p-7.6pp cap— net+34/med+22.0) |
| asia | (°▼i-24.6pp (0/2) · p+26.1pp cap81.0 net+81/med+40.5) | ▼i-2.3pp (6/26) · p+9.2pp cap60.5 net-17/med-2.8 |

- backtest payoff: right +99 / wrong -40 / net +59 pts; median per fire +13.25 (n=4)
- backtest best call: 2026-07-30 09:10 +207.5pts remaining (episode 291.0pts, major)
- backtest worst false alarm: 2026-07-30 09:10 -83.5pts adverse
- forward payoff: right +2466 / wrong -1013 / net +1453 pts; median per fire +6.45 (n=60)
- forward best call: 2026-10-22 12:09 +366.5pts remaining (episode 353.0pts, major)
- forward worst false alarm: 2026-10-22 15:39 -190.0pts adverse
- earliness (backtest): median 207.5 pts of move remaining at fire (n=1)

### H4 — 1 signal
*In an established trend, a quiet (low-volume) pullback resolves with trend resumption.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H4** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+18.1pp (5/13) · p+14.4pp cap83.0 net+194/med+15.0) | (°▲i+18.8pp (2/5) · p-4.7pp cap192.5 net+436/med+69.0) |
| london | (°▼i-22.8pp (0/7) · p+34.4pp cap83.0 net+392/med+71.0) | — |
| overlap | (°▼i-9.1pp (0/1) · p-33.1pp cap— net-166/med-165.5) | (°▼i-9.3pp (0/2) · p+17.9pp cap192.5 net+262/med+130.8) |
| ny_only | — | (°▲i+48.5pp (2/3) · p-12.7pp cap— net+175/med+22.5) |
| dead | (°▲i+85.3pp (5/5) · p-7.3pp cap— net-33/med-6.9) | — |
| asia | — | — |

- backtest payoff: right +410 / wrong -216 / net +194 pts; median per fire +15.00 (n=13)
- backtest best call: 2026-08-03 22:58 +63.0pts remaining (episode 86.0pts)
- backtest worst false alarm: 2026-08-03 14:10 -174.0pts adverse
- forward payoff: right +436 / wrong +0 / net +436 pts; median per fire +69.00 (n=5)
- forward best call: 2026-12-15 17:43 +44.0pts remaining (episode 202.6pts)
- forward worst false alarm: 2026-12-15 18:00 -189.0pts adverse
- earliness (backtest): median 63.0 pts of move remaining at fire (n=1)

### H5 — 1 signal
*A buying climax that extends far above its trend mean mean-reverts (climax-extension fade; registered short-side only).*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H5** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-20.4pp (0/1) · p-24.1pp cap— net-135/med-135.0) | (°▼i-21.2pp (0/5) · p+55.3pp cap179.5 net-15/med+27.0) |
| london | (°▼i-22.8pp (0/1) · p-37.0pp cap— net-135/med-135.0) | (°▼i-23.0pp (0/4) · p+38.8pp cap215.0 net-42/med+28.2) |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | (°▼i-25.4pp (0/1) · p+74.6pp cap61.0 net+27/med+27.0) |

- backtest payoff: right +0 / wrong -135 / net -135 pts; median per fire -135.00 (n=1)
- backtest worst false alarm: 2026-07-28 11:30 -135.0pts adverse
- forward payoff: right +163 / wrong -178 / net -15 pts; median per fire +27.00 (n=5)
- forward worst false alarm: 2026-10-27 11:00 +10.0pts adverse

### H6 — 1 signal
*A wide-spread rejection bar at a session extreme (measured day-relative, volume-agnostic) reverses away from the extreme.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H6**: see the register entry (status there is authoritative).
- Question **Q2-H6**: see the register entry (status there is authoritative).
- Question **Q3-H6**: see the register entry (status there is authoritative).
**S0-H6** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-8.5pp (3/52) · p-19.9pp cap164.5 [cls 41.1%/14.3%i] net-1151/med-25.2 | ▲i+2.1pp (113/721) · p+0.8pp cap140.0 [cls 40.9%/13.6%i] net-4166/med-2.1 |
| london | ▼i-5.8pp (3/24) · p-29.3pp cap164.5 [cls 41.8%/18.3%i] net-664/med-30.0 | ·i+1.6pp (61/324) · p+0.4pp cap120.0 [cls 41.0%/17.2%i] net-580/med-6.0 |
| overlap | (°▼i-7.9pp (0/18) · p-13.7pp cap148.5 [cls 41.5%/7.9%i] net+234/med+6.8) | ▲i+5.8pp (34/282) · p+1.1pp cap181.0 [cls 43.6%/6.3%i] net-3234/med+7.8 |
| ny_only | (°▼i-5.4pp (0/6) · p+8.1pp cap329.0 [cls 41.9%/5.4%i] net-856/med-92.0) | ▲i+2.2pp (3/22) · p-3.0pp cap167.5 [cls 25.7%/11.4%i] net-34/med-17.3 |
| dead | (°▼i-7.4pp (0/3) · p-13.2pp cap— [cls 13.2%/7.4%i] net+58/med+5.5) | (°▲i+6.6pp (3/18) · p+3.7pp cap81.5 [cls 13.0%/10.1%i] net+180/med-10.0) |
| asia | (°▼i-19.9pp (0/1) · p-39.9pp cap— [cls 39.9%/19.9%i] net+77/med+77.0) | ·i-1.0pp (12/75) · p+0.2pp cap74.0 [cls 43.8%/17.0%i] net-498/med+1.0 |

- backtest payoff: right +1398 / wrong -2549 / net -1151 pts; median per fire -25.25 (n=52)
- backtest best call: 2026-07-28 12:23 +197.5pts remaining (episode 226.5pts, major)
- backtest worst false alarm: 2026-07-28 15:11 -288.5pts adverse
- forward payoff: right +34441 / wrong -38607 / net -4166 pts; median per fire -2.10 (n=719)
- forward best call: 2026-11-20 13:02 +591.9pts remaining (episode 652.9pts, major)
- forward worst false alarm: 2026-11-17 15:05 -624.5pts adverse
- earliness (backtest): median 27.5 pts of move remaining at fire (n=3)

### H7 — 1 signal
*Quiet decline at a session extreme is disguised accumulation: effortless (low-volume) weakness reverses UP once selling fails to attract participation (mirror: quiet advance at a high reverses down).*
Grading: directional + either-direction (dual). Latest review: keep-watching (recommendation).

- Question **Q1-H7**: see the register entry (status there is authoritative).
**S0-H7** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+11.3pp (13/41) · p-2.1pp cap111.0 net+205/med-9.0 | ▲i+2.8pp (120/500) · p+0.9pp cap103.0 net-1697/med+3.0 |
| london | (°▲i+21.0pp (7/16) · p-5.8pp cap111.0 net-161/med-7.0) | ·i+0.1pp (36/156) · p-5.4pp cap132.8 net-2698/med-22.8 |
| overlap | (°▼i-9.1pp (0/3) · p+33.6pp cap287.0 net+471/med+272.0) | ▲i+6.9pp (11/68) · p+4.7pp cap184.0 net-138/med-5.0 |
| ny_only | (°▼i-19.2pp (0/4) · p-13.5pp cap— net-21/med-5.0) | ·i+1.1pp (16/83) · p-7.9pp cap130.5 net+1356/med+24.0 |
| dead | (°▲i+10.3pp (1/4) · p-7.3pp cap— net-1/med-2.0) | ▲i+3.0pp (8/36) · p+3.5pp cap83.8 net+342/med+9.0 |
| asia | (°▲i+11.1pp (5/14) · p-9.6pp cap76.0 net-84/med-13.8) | ▲i+5.8pp (49/157) · p+4.5pp cap61.5 net-559/med+3.5 |

- backtest payoff: right +1609 / wrong -1404 / net +205 pts; median per fire -9.00 (n=41)
- backtest best call: 2026-07-31 09:51 +528.0pts remaining (episode 569.0pts, major)
- backtest worst false alarm: 2026-07-28 10:48 -242.0pts adverse
- forward payoff: right +17255 / wrong -18953 / net -1697 pts; median per fire +3.00 (n=500)
- forward best call: 2026-11-09 06:59 +791.5pts remaining (episode 873.0pts, major)
- forward worst false alarm: 2026-11-05 15:33 -596.0pts adverse
- earliness (backtest): median 110.5 pts of move remaining at fire (n=11)

**S0-H7 (either-dir)** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+5.9pp (18/41) · p-3.4pp cap66.5 | ▼i-6.4pp (166/500) · p+5.6pp cap44.8 |
| london | (°·i+1.4pp (7/16) · p+1.8pp cap60.5) | ▼i-11.6pp (50/156) · p+2.0pp cap44.5 |
| overlap | (°▼i-18.3pp (0/3) · p+5.6pp cap287.0) | ·i+0.5pp (13/68) · p+8.0pp cap102.2 |
| ny_only | (°▼i-10.3pp (1/4) · p-26.1pp cap—) | ▼i-6.2pp (23/83) · p-12.6pp cap35.8 |
| dead | (°▲i+21.4pp (2/4) · p-14.5pp cap—) | ·i+1.3pp (13/36) · p+4.5pp cap60.6 |
| asia | (°▲i+11.7pp (8/14) · p-16.6pp cap37.0) | ▼i-4.0pp (67/157) · p+8.8pp cap35.5 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-31 09:51 +528.0pts remaining (episode 569.0pts, major)
- backtest worst false alarm: 2026-07-30 16:13 -170.0pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-12-10 10:11 +851.5pts remaining (episode 885.6pts, major)
- forward worst false alarm: 2026-11-24 16:26 -221.0pts adverse
- earliness (backtest): median 85.0 pts of move remaining at fire (n=13)

### H8 — 1 signal
*Reversal-signature bar anatomy (upthrust/spring) predicts imminent range expansion irrespective of direction.*
Grading: either-direction. Latest review: keep-watching (recommendation).

**S0-H8** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-11.3pp (75/281) · p+8.1pp cap74.5 | ▼i-5.8pp (1243/3681) · p+0.5pp cap68.0 |
| london | ▼i-3.7pp (24/62) · p+8.8pp cap54.0 | ▼i-6.3pp (330/883) · p-0.3pp cap84.0 |
| overlap | (°▼i-18.3pp (0/22) · p+20.7pp cap114.2) | ▼i-4.9pp (41/299) · p+3.9pp cap143.8 |
| ny_only | ▼i-25.3pp (6/60) · p+37.2pp cap154.5 | ▼i-8.1pp (188/730) · p+7.0pp cap128.5 |
| dead | ▼i-11.5pp (7/41) · p+9.9pp cap10.5 | ▼i-5.0pp (144/483) · p+1.7pp cap57.5 |
| asia | ▼i-5.8pp (38/96) · p-7.7pp cap47.2 | ▼i-4.7pp (540/1286) · p+1.3pp cap47.0 |

- backtest payoff: n/a by construction (either-direction)
- backtest best call: 2026-07-29 10:42 +781.0pts remaining (episode 752.0pts, major)
- backtest worst false alarm: 2026-07-27 16:47 -152.0pts adverse
- forward payoff: n/a by construction (either-direction)
- forward best call: 2026-11-04 02:58 +1969.0pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-11-05 17:25 -356.0pts adverse
- earliness (backtest): median 101.5 pts of move remaining at fire (n=27)

### H9 — 2 signals
*Persistent lower-TF directional pressure that recruits expanding participation at the parent timeframe precedes continuation beyond what the parent label alone predicts; pressure without participation expansion does not.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q2-H9**: see the register entry (status there is authoritative).
**S0-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-10.4pp (4/40) · p-1.6pp cap66.0 net-353/med-14.7 | ▲i+4.2pp (255/1004) · p-4.3pp cap87.0 net-1603/med-0.4 |
| london | (°▲i+10.5pp (1/3) · p-3.7pp cap52.0 net-198/med-61.5) | ▲i+8.6pp (80/253) · p-3.0pp cap89.9 net-1830/med+4.9 |
| overlap | (°▼i-9.1pp (0/2) · p-33.1pp cap— net-19/med-9.5) | ▲i+15.1pp (20/82) · p-15.0pp cap176.0 net-782/med-19.0 |
| ny_only | (°▼i-9.2pp (1/10) · p-3.5pp cap464.5 net-196/med-66.5) | ▼i-2.4pp (41/259) · p-1.9pp cap150.5 net-418/med-6.0 |
| dead | (°▼i-14.7pp (0/7) · p-7.3pp cap— net+60/med+15.5) | ▲i+6.6pp (24/93) · p-5.4pp cap114.5 net-210/med-3.5 |
| asia | (°▼i-13.5pp (2/18) · p+15.0pp cap66.0 net-1/med-11.2) | ▲i+3.0pp (90/317) · p-1.1pp cap61.6 net+1637/med+4.5 |

- backtest payoff: right +876 / wrong -1229 / net -353 pts; median per fire -14.70 (n=38)
- backtest best call: 2026-07-27 11:30 +484.5pts remaining (episode 547.5pts, major)
- backtest worst false alarm: 2026-08-03 17:15 -176.0pts adverse
- forward payoff: right +25510 / wrong -27113 / net -1603 pts; median per fire -0.40 (n=996)
- forward best call: 2026-12-18 13:00 +865.6pts remaining (episode 918.0pts, major)
- forward worst false alarm: 2026-11-05 14:00 -787.0pts adverse
- earliness (backtest): median 463.0 pts of move remaining at fire (n=3)

**S1-H9** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-9.3pp (1/9) · p-1.9pp cap273.0 net+460/med+1.5) | ▼i-16.3pp (8/163) · p-2.0pp cap150.5 net+60/med+8.0 |
| london | (°▲i+77.2pp (1/1) · p-37.0pp cap— net-38/med-38.0) | ▼i-12.6pp (5/48) · p-5.0pp cap145.5 net-520/med-2.7 |
| overlap | — | (°▼i-9.3pp (0/6) · p-32.1pp cap— net-448/med-48.8) |
| ny_only | (°▼i-19.2pp (0/4) · p+11.5pp cap464.5 net+421/med+15.3) | ▼i-13.5pp (2/43) · p+3.6pp cap265.5 net+29/med-13.0 |
| dead | — | (°▼i-19.2pp (0/13) · p+7.8pp cap114.5 net+228/med+14.0) |
| asia | (°▼i-24.6pp (0/4) · p+1.1pp cap81.5 net+76/med+12.8) | ▼i-23.5pp (1/53) · p-0.9pp cap178.5 net+771/med+14.6 |

- backtest payoff: right +601 / wrong -141 / net +460 pts; median per fire +1.50 (n=9)
- backtest best call: 2026-07-27 11:30 +484.5pts remaining (episode 547.5pts, major)
- backtest worst false alarm: 2026-07-27 16:10 -84.0pts adverse
- forward payoff: right +6526 / wrong -6466 / net +60 pts; median per fire +8.00 (n=163)
- forward best call: 2026-11-25 10:15 +273.4pts remaining (episode 281.5pts)
- forward worst false alarm: 2026-10-29 09:45 -427.0pts adverse
- earliness (backtest): median 484.5 pts of move remaining at fire (n=1)

### H10 — 1 signal
*In an established 1-minute trend, no-demand/no-supply prints in the trend's direction signal continuation.*
Grading: directional. Latest review: deprioritize (recommendation).

**S0-H10** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.9pp (30/154) · p-0.1pp cap71.0 net+1774/med+11.0 | ▼i-2.0pp (642/3345) · p-3.1pp cap80.0 net-2104/med-1.0 |
| london | ▼i-17.8pp (2/40) · p+3.0pp cap116.0 net+1480/med+27.5 | ▼i-2.6pp (180/882) · p-2.5pp cap98.5 net-3490/med-6.0 |
| overlap | (°▼i-9.1pp (0/5) · p-33.1pp cap— net+36/med+33.0) | ▼i-2.0pp (16/220) · p-7.6pp cap137.0 net+1166/med-2.0 |
| ny_only | ▼i-3.8pp (4/26) · p+1.9pp cap80.9 net-348/med+48.8 | ▲i+6.6pp (185/747) · p-1.7pp cap131.5 net+4462/med+7.1 |
| dead | ▲i+15.3pp (6/20) · p-7.3pp cap— net-74/med-5.7 | ▼i-7.0pp (42/343) · p-2.1pp cap62.5 net-1076/med-0.5 |
| asia | ▲i+4.0pp (18/63) · p+3.1pp cap50.5 net+680/med+8.0 | ▼i-6.4pp (219/1153) · p-1.9pp cap53.0 net-3166/med-1.0 |

- backtest payoff: right +4228 / wrong -2454 / net +1774 pts; median per fire +11.00 (n=154)
- backtest best call: 2026-07-31 10:20 +555.5pts remaining (episode 569.0pts, major)
- backtest worst false alarm: 2026-08-03 17:10 -197.0pts adverse
- forward payoff: right +77218 / wrong -79322 / net -2104 pts; median per fire -1.00 (n=3342)
- forward best call: 2026-11-05 12:40 +2057.0pts remaining (episode 2148.0pts, major)
- forward worst false alarm: 2026-11-18 13:58 -492.5pts adverse
- earliness (backtest): median 87.5 pts of move remaining at fire (n=11)

### H11 — 2 signals
*Price entering a low-volume price zone traverses it faster than baseline; entering a high-volume node it stalls or reverses at above-baseline rates.*
Grading: directional. Latest review: keep-watching (recommendation).

- Question **Q1-H11**: see the register entry (status there is authoritative).
- Question **Q2-H11**: see the register entry (status there is authoritative).
**S0-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i-0.8pp (81/413) · p+3.0pp cap98.0 net+1254/med+3.0 | ▼i-3.6pp (707/4006) · p+0.8pp cap105.5 net+19013/med+1.9 |
| london | ▼i-7.5pp (25/163) · p-0.2pp cap91.2 net-404/med+5.0 | ▼i-5.1pp (215/1201) · p+3.3pp cap112.5 net+10171/med+7.0 |
| overlap | (°▼i-5.3pp (1/26) · p+20.7pp cap261.2 net+491/med+4.0) | ▼i-2.0pp (25/342) · p-0.8pp cap191.0 net+1273/med-3.5 |
| ny_only | ▲i+9.4pp (12/42) · p-1.6pp cap239.5 net+1037/med+15.2 | ▼i-2.1pp (141/878) · p+1.7pp cap143.8 net+3611/med+1.2 |
| dead | ▼i-6.7pp (4/50) · p+14.7pp cap99.5 net+478/med+1.2 | ▼i-3.5pp (64/407) · p+1.0pp cap84.0 net+490/med-0.2 |
| asia | ▲i+4.9pp (39/132) · p-7.2pp cap62.5 net-348/med+2.0 | ▼i-3.2pp (262/1178) · p-1.6pp cap67.5 net+3469/med+2.0 |

- backtest payoff: right +12694 / wrong -11440 / net +1254 pts; median per fire +3.00 (n=413)
- backtest best call: 2026-07-31 09:39 +496.0pts remaining (episode 569.0pts, major)
- backtest worst false alarm: 2026-07-31 13:24 -492.5pts adverse
- forward payoff: right +133834 / wrong -114821 / net +19013 pts; median per fire +1.90 (n=4003)
- forward best call: 2026-12-15 11:52 +867.5pts remaining (episode 996.1pts, major)
- forward worst false alarm: 2026-11-05 15:23 -681.0pts adverse
- earliness (backtest): median 83.0 pts of move remaining at fire (n=23)

**S1-H11** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+4.5pp (47/189) · p+0.8pp cap167.0 net+1560/med+0.5 | ▼i-3.9pp (779/4510) · p+3.7pp cap100.2 net+7630/med+1.0 |
| london | (°▼i-13.7pp (1/11) · p+8.5pp cap194.5 net+136/med-24.5) | ▼i-4.9pp (305/1683) · p+2.4pp cap106.8 net+11816/med+7.5 |
| overlap | (°▲i+25.4pp (10/29) · p+11.7pp cap250.5 net+278/med+23.0) | ▼i-3.6pp (30/528) · p-2.2pp cap157.8 net-5618/med-8.2 |
| ny_only | ▼i-12.8pp (3/47) · p+14.2pp cap181.4 net+1460/med+17.0 | ·i-1.8pp (102/623) · p-2.6pp cap145.0 net-2034/med-6.5 |
| dead | ▲i+26.2pp (9/22) · p+10.9pp cap86.0 net+232/med+18.2 | ▼i-6.5pp (42/331) · p+3.6pp cap91.5 net+1243/med+0.0 |
| asia | ▲i+5.4pp (24/80) · p-8.9pp cap66.2 net-546/med-6.2 | ▼i-3.1pp (300/1345) · p+2.3pp cap65.5 net+2224/med+0.0 |

- backtest payoff: right +9216 / wrong -7657 / net +1560 pts; median per fire +0.50 (n=189)
- backtest best call: 2026-07-28 04:46 +523.0pts remaining (episode 543.0pts, major)
- backtest worst false alarm: 2026-07-29 18:58 -665.0pts adverse
- forward payoff: right +145490 / wrong -137860 / net +7630 pts; median per fire +1.00 (n=4504)
- forward best call: 2026-11-25 13:47 +1055.5pts remaining (episode 1081.1pts, major)
- forward worst false alarm: 2026-11-25 16:38 -707.9pts adverse
- earliness (backtest): median 97.5 pts of move remaining at fire (n=8)

### H12 — 1 signal
*A zone showing repeated visits with elevated volume, diminishing range-per-unit-volume, and drying pullback volume precedes a directional move away from the zone in the absorber's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H12** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | (°▼i-21.2pp (0/1) · p-24.7pp cap— net+20/med+19.9) |
| london | — | (°▼i-23.0pp (0/1) · p-36.2pp cap— net+20/med+19.9) |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |

- forward payoff: right +20 / wrong +0 / net +20 pts; median per fire +19.90 (n=1)
- forward worst false alarm: 2026-09-16 08:34 -11.0pts adverse

### H13 — 1 signal
*After price breaks out of the session value area on declining volume and reclaims it on expanding volume, it continues toward the far side of the value area.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H13** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▲i+79.6pp (1/1) · p-24.1pp cap— net-206/med-206.0) | ▼i-11.8pp (3/32) · p+6.5pp cap147.5 net-146/med-1.2 |
| london | (°▲i+77.2pp (1/1) · p-37.0pp cap— net-206/med-206.0) | (°▼i-15.9pp (1/14) · p+6.7pp cap136.7 net+324/med+10.5) |
| overlap | — | (°▼i-9.3pp (0/6) · p+1.2pp cap173.7 net-602/med-72.8) |
| ny_only | — | (°▲i+6.8pp (1/4) · p+12.3pp cap125.0 net+140/med+27.8) |
| dead | — | — |
| asia | — | (°▼i-12.9pp (1/8) · p-12.9pp cap47.0 net-8/med-1.2) |

- backtest payoff: right +0 / wrong -206 / net -206 pts; median per fire -206.00 (n=1)
- backtest best call: 2026-07-28 10:27 +-158.5pts remaining (episode 93.5pts)
- backtest worst false alarm: 2026-07-28 10:27 -252.0pts adverse
- forward payoff: right +1120 / wrong -1266 / net -146 pts; median per fire -1.25 (n=32)
- forward best call: 2026-12-22 05:45 +45.0pts remaining (episode 93.5pts, major)
- forward worst false alarm: 2026-12-18 14:33 -370.6pts adverse
- earliness (backtest): median -158.5 pts of move remaining at fire (n=1)

### H14 — 1 signal
*Counter-trend No Demand / No Supply prints in an established trend mark absorption and precede trend continuation.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H14** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+4.6pp (37/148) · p+3.6pp cap72.5 net+2606/med+12.5 | ▼i-2.4pp (589/3132) · p-1.9pp cap83.0 net+1068/med-1.0 |
| london | ▼i-16.4pp (3/47) · p+11.9pp cap106.0 net+1414/med+12.5 | ▼i-2.3pp (176/849) · p-1.2pp cap96.5 net-3361/med-5.1 |
| overlap | (°▼i-9.1pp (0/7) · p-33.1pp cap— net-40/med+17.0) | ▼i-4.7pp (9/196) · p-7.1pp cap159.1 net+2457/med+2.2 |
| ny_only | ▼i-2.0pp (5/29) · p-3.2pp cap84.4 net+804/med+53.0 | ▲i+7.0pp (185/734) · p+0.5pp cap146.0 net+3697/med+4.7 |
| dead | (°▲i+37.9pp (10/19) · p-2.0pp cap104.9 net-80/med-14.4) | ▼i-7.6pp (35/303) · p+2.6pp cap61.5 net-642/med+1.0 |
| asia | ▲i+16.7pp (19/46) · p+6.5pp cap40.8 net+508/med+7.5 | ▼i-7.9pp (184/1050) · p-2.5pp cap54.0 net-1082/med-1.5 |

- backtest payoff: right +4618 / wrong -2012 / net +2606 pts; median per fire +12.50 (n=148)
- backtest best call: 2026-08-03 05:18 +451.0pts remaining (episode 472.0pts, major)
- backtest worst false alarm: 2026-07-28 13:00 -258.0pts adverse
- forward payoff: right +77043 / wrong -75974 / net +1068 pts; median per fire -1.00 (n=3130)
- forward best call: 2026-09-16 16:41 +879.1pts remaining (episode 925.1pts, major)
- forward worst false alarm: 2026-11-18 13:51 -534.5pts adverse
- earliness (backtest): median 71.0 pts of move remaining at fire (n=12)

### H15 — 1 signal
*A range sweep followed by aggressive traversal to the opposite boundary continues toward the range's volume center.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H15** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | — | — |
| london | — | — |
| overlap | — | — |
| ny_only | — | — |
| dead | — | — |
| asia | — | — |


### H16 — 1 signal
*The opening session's direction predicts the closing session's direction.*
Grading: directional. Latest review: keep-watching (recommendation).

**S0-H16** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | (°▼i-20.4pp (0/10) · p+25.9pp cap100.0 net+522/med+37.5) | ▼i-11.7pp (9/95) · p-3.6pp cap116.2 net+760/med+2.0 |
| london | — | — |
| overlap | — | — |
| ny_only | (°▼i-19.2pp (0/10) · p+36.5pp cap100.0 net+522/med+37.5) | ▼i-8.7pp (9/95) · p+8.4pp cap116.2 net+760/med+2.0 |
| dead | — | — |
| asia | — | — |

- backtest payoff: right +588 / wrong -66 / net +522 pts; median per fire +37.50 (n=10)
- backtest worst false alarm: 2026-07-28 19:30 -58.0pts adverse
- forward payoff: right +3399 / wrong -2638 / net +760 pts; median per fire +2.00 (n=95)
- forward best call: 2026-12-01 20:30 +76.5pts remaining (episode 81.5pts)
- forward worst false alarm: 2026-11-20 20:30 -314.5pts adverse

### H17 — 1 signal
*A climax reversal signal followed by absorption within five bars — effort meeting a quiet counter-party — marks a genuine exhaustion turn: the two-chapter story (exhaustion needs absorption to become reversal).*
Grading: directional. Latest review: rows (recommendation).

**S0-H17** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▲i+2.7pp (6/26) · p+2.8pp cap119.5 net-167/med-10.5 | ▲i+4.2pp (125/493) · p+1.1pp cap97.0 net-68/med+1.5 |
| london | (°▲i+17.2pp (4/10) · p-7.0pp cap157.5 net+113/med+12.2) | ▲i+5.7pp (48/167) · p-6.3pp cap128.0 net-1020/med-16.5 |
| overlap | — | (°▲i+4.0pp (2/15) · p-12.1pp cap195.0 net-903/med-83.0) |
| ny_only | (°▲i+30.8pp (1/2) · p-13.5pp cap— net-281/med-140.5) | ▼i-2.2pp (12/75) · p+10.0pp cap179.0 net+979/med+2.5 |
| dead | (°▲i+10.3pp (1/4) · p-7.3pp cap— net-211/med-48.2) | ·i+0.8pp (13/65) · p+3.2pp cap85.0 net-199/med+4.0 |
| asia | (°▼i-24.6pp (0/10) · p+16.1pp cap75.8 net+212/med+33.2) | ▲i+3.8pp (50/171) · p+3.8pp cap76.5 net+1074/med+7.0 |

- backtest payoff: right +792 / wrong -958 / net -167 pts; median per fire -10.50 (n=26)
- backtest best call: 2026-07-29 10:09 +794.0pts remaining (episode 752.0pts, major)
- backtest worst false alarm: 2026-07-29 16:25 -203.5pts adverse
- forward payoff: right +16526 / wrong -16594 / net -68 pts; median per fire +1.50 (n=493)
- forward best call: 2026-11-04 03:25 +1993.5pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-11-20 14:27 -436.1pts adverse
- earliness (backtest): median 110.0 pts of move remaining at fire (n=6)

### H18 — 1 signal
*A gap-traversal signal followed by a same-direction effortless print within five bars — travel meeting no opposition — continues: the map says vacuum, the tape confirms no resistance.*
Grading: directional. Latest review: rows (recommendation).

**S0-H18** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ·i+0.5pp (14/67) · p+2.8pp cap102.5 net+355/med+2.5 | ▼i-6.4pp (88/595) · p-0.2pp cap117.7 net+858/med+0.8 |
| london | ▼i-4.9pp (5/28) · p+2.3pp cap87.5 net+681/med+46.2 | ▼i-9.7pp (24/181) · p+1.9pp cap109.5 net-726/med+3.0 |
| overlap | (°▼i-9.1pp (0/9) · p+11.3pp cap252.2 net-157/med-78.0) | ▼i-2.1pp (5/69) · p+8.5pp cap184.0 net+770/med+2.0 |
| ny_only | (°▼i-2.5pp (1/6) · p+3.2pp cap147.5 net-94/med-19.0) | ▼i-2.6pp (20/128) · p-1.8pp cap154.5 net+203/med+2.2 |
| dead | (°▼i-14.7pp (0/5) · p-7.3pp cap— net+32/med-6.6) | ▲i+2.6pp (12/55) · p-2.1pp cap98.5 net-540/med-7.0 |
| asia | (°▲i+17.5pp (8/19) · p-13.4pp cap61.5 net-107/med+2.5) | ▼i-8.7pp (27/162) · p-5.6pp cap70.5 net+1151/med+1.2 |

- backtest payoff: right +2707 / wrong -2352 / net +355 pts; median per fire +2.50 (n=67)
- backtest best call: 2026-08-03 05:12 +445.5pts remaining (episode 472.0pts, major)
- backtest worst false alarm: 2026-07-28 15:04 -332.5pts adverse
- forward payoff: right +19593 / wrong -18734 / net +858 pts; median per fire +0.75 (n=594)
- forward best call: 2026-12-10 10:22 +851.6pts remaining (episode 885.6pts, major)
- forward worst false alarm: 2026-11-23 13:51 -615.5pts adverse
- earliness (backtest): median 109.2 pts of move remaining at fire (n=10)

### H19 — 1 signal
*A probe-failure reversal signal followed by continued wide-loud effort in the anchor bar's own close direction within five bars is NOT the start of the claimed reversal — a SUPPRESSION/FADE configuration, and it says so.*
Grading: directional. Latest review: rows (recommendation).

- Question **Q1-H19**: see the register entry (status there is authoritative).
**S0-H19** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-10.5pp (17/172) · p+10.2pp cap130.0 net+2236/med+3.2 | ·i-1.8pp (482/2485) · p-2.0pp cap128.2 net-21684/med-6.0 |
| london | ▼i-4.0pp (6/32) · p+6.8pp cap135.5 net+708/med+34.0 | ·i+0.7pp (129/544) · p-4.4pp cap129.0 net-4550/med-4.0 |
| overlap | (°▼i-9.1pp (0/12) · p+58.6pp cap144.0 net+894/med+109.5) | ▼i-2.0pp (16/218) · p+0.0pp cap210.0 net-6528/med-28.2 |
| ny_only | ▼i-14.4pp (2/42) · p+24.6pp cap317.8 net+879/med+3.2 | ▼i-2.2pp (87/544) · p+3.7pp cap252.4 net-1796/med-5.3 |
| dead | ▼i-11.6pp (1/32) · p+8.3pp cap107.0 net-17/med-1.0 | ▼i-5.7pp (42/310) · p+0.1pp cap91.3 net-2675/med-7.0 |
| asia | ▼i-9.8pp (8/54) · p+0.2pp cap68.5 net-228/med-3.0 | ·i-1.5pp (208/869) · p-1.5pp cap83.2 net-6136/med-3.0 |

- backtest payoff: right +9284 / wrong -7047 / net +2236 pts; median per fire +3.25 (n=172)
- backtest best call: 2026-07-28 04:49 +523.0pts remaining (episode 543.0pts, major)
- backtest worst false alarm: 2026-07-29 19:00 -643.0pts adverse
- forward payoff: right +95661 / wrong -117345 / net -21684 pts; median per fire -6.00 (n=2484)
- forward best call: 2026-11-04 03:24 +1990.5pts remaining (episode 2016.0pts, major)
- forward worst false alarm: 2026-11-05 14:33 -1086.5pts adverse
- earliness (backtest): median 100.0 pts of move remaining at fire (n=12)

### H20 — 1 signal
*A wide-bar close-through of a session extreme (the same conditioned wide-bar class the retest anchor fires on; resolution = the close beyond the level, not a rejection back inside) initiates continuation in the break direction.*
Grading: directional. Latest review: rows (recommendation).

**S0-H20** — session × window grid (cells as in the matrix):

| session | backtest | forward |
|---|---|---|
| whole | ▼i-10.9pp (2/58) · p-13.5pp cap111.8 [cls 41.1%/14.3%i] net+27/med+18.2 | ▼i-10.9pp (19/700) · p+2.1pp cap146.0 [cls 40.9%/13.6%i] net+4787/med+2.2 |
| london | ▼i-12.9pp (2/37) · p-17.5pp cap87.5 [cls 41.8%/18.3%i] net-532/med+4.5 | ▼i-14.4pp (9/320) · p+5.9pp cap119.5 [cls 41.0%/17.2%i] net+705/med+10.6 |
| overlap | (°▼i-7.9pp (0/12) · p+0.2pp cap156.5 [cls 41.5%/7.9%i] net+728/med+69.0) | ▼i-5.8pp (1/214) · p+3.6pp cap199.0 [cls 43.6%/6.3%i] net+5897/med+16.2 |
| ny_only | (°▼i-5.4pp (0/4) · p-16.9pp cap217.5 [cls 41.9%/5.4%i] net-81/med-9.4) | ▼i-3.4pp (6/75) · p+9.0pp cap280.8 [cls 25.7%/11.4%i] net+941/med+5.5 |
| dead | (°▼i-7.4pp (0/2) · p-13.2pp cap— [cls 13.2%/7.4%i] net-51/med-25.7) | (°▼i-2.4pp (1/13) · p-13.0pp cap— [cls 13.0%/10.1%i] net-576/med-42.0) |
| asia | (°▼i-19.9pp (0/3) · p-6.6pp cap40.5 [cls 39.9%/19.9%i] net-36/med+11.0) | ▼i-14.4pp (2/78) · p-13.0pp cap75.2 [cls 43.8%/17.0%i] net-2180/med-22.5 |

- backtest payoff: right +1911 / wrong -1883 / net +27 pts; median per fire +18.25 (n=58)
- backtest best call: 2026-07-28 12:44 +200.0pts remaining (episode 347.0pts, major)
- backtest worst false alarm: 2026-07-27 13:28 -308.4pts adverse
- forward payoff: right +39270 / wrong -34483 / net +4787 pts; median per fire +2.25 (n=700)
- forward best call: 2026-11-20 17:38 +747.0pts remaining (episode 717.1pts, major)
- forward worst false alarm: 2026-12-09 20:22 -622.9pts adverse
- earliness (backtest): median 200.0 pts of move remaining at fire (n=1)


---

Appendix: the per-session detail beyond London and every horizon-mark payoff live in hypothesis_performance.json (generated, same run).

<!-- run: 20261228T214002Z-40758b0 tree_hash: 40758b08cb2142d6410801058639ac652f5d12ef manifest_hash: ed2b31965adff5b38cdb9b9accfb0e27216f90afc80462a9bd57f0d31a1f2973 -->
