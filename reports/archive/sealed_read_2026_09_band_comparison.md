# September sealed window — page band versus script band, every floor verdict (register 152 addendum)

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Page = reports/sealed_read_2026_09.md (the record; its generator was never committed). Script = backtest/sealed_read.py on the journal of 2026-12-22. The statistic is the page's. A verdict is band-sensitive if it differs between the two bands.

| question | cell | statistic | page band | script band | verdict, page band | verdict, script band | band-sensitive |
|---|---|---|---|---|---|---|---|
| scalp net vs member band | R-SCALP-H6 uk100fut | +21.1 | [-503.8 .. 52.8] | [-432.7 .. 26.6] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6-REF uk100fut | -124.4 | [-503.8 .. 52.8] | [-432.7 .. 26.6] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6 ger40fut | -100.5 | [-580.5 .. 393.8] | [-505.3 .. 670.0] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6-REF ger40fut | +79.9 | [-580.5 .. 393.8] | [-505.3 .. 670.0] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6 nas100fut | +104.7 | [-958.0 .. 777.0] | [-1331.0 .. 490.5] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6-REF nas100fut | +22.5 | [-958.0 .. 777.0] | [-1331.0 .. 490.5] | inside | inside | no |
| scalp net vs member band | R-SCALP-H6 us30fut | -1289.4 | [-1243.7 .. 1374.9] | [-1271.8 .. 1607.7] | below min | below min | no |
| scalp net vs member band | R-SCALP-H6-REF us30fut | -813.6 | [-1243.7 .. 1374.9] | [-1271.8 .. 1607.7] | inside | inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 uk100fut pooled@30 | +9.1 | [-9.4 .. 66.7] | [-12.6 .. 62.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 uk100fut pooled@50 | -5.5 | [-4.3 .. 183.8] | [-22.8 .. 182.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 uk100fut tod@30 | -9.3 | [-18.8 .. 42.7] | [-22.7 .. 80.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 uk100fut tod@50 | -12.6 | [-37.9 .. 111.0] | [-35.1 .. 112.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 uk100fut joint@50 | -7.4 | [-11.3 .. 95.6] | [-9.8 .. 63.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF uk100fut pooled@30 | +24.7 | [-9.4 .. 66.7] | [-12.6 .. 62.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF uk100fut pooled@50 | +5.3 | [-4.3 .. 183.8] | [-22.8 .. 182.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF uk100fut tod@30 | +20.0 | [-18.8 .. 42.7] | [-22.7 .. 80.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF uk100fut tod@50 | +6.5 | [-37.9 .. 111.0] | [-35.1 .. 112.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF uk100fut joint@50 | +22.8 | [-11.3 .. 95.6] | [-9.8 .. 63.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 ger40fut pooled@30 | +36.6 | [-84.0 .. 156.4] | [-42.0 .. 157.2] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 ger40fut pooled@50 | +54.4 | [-130.9 .. 203.7] | [-99.7 .. 254.5] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 ger40fut tod@30 | +26.0 | [-75.7 .. 278.0] | [-159.6 .. 76.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 ger40fut tod@50 | +34.8 | [-189.4 .. 246.3] | [-125.4 .. 172.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 ger40fut joint@50 | +45.5 | [-48.2 .. 138.8] | [-53.6 .. 99.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF ger40fut pooled@30 | -7.3 | [-84.0 .. 156.4] | [-42.0 .. 157.2] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF ger40fut pooled@50 | +15.9 | [-130.9 .. 203.7] | [-99.7 .. 254.5] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF ger40fut tod@30 | -46.7 | [-75.7 .. 278.0] | [-159.6 .. 76.4] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF ger40fut tod@50 | -65.9 | [-189.4 .. 246.3] | [-125.4 .. 172.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF ger40fut joint@50 | -48.8 | [-48.2 .. 138.8] | [-53.6 .. 99.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 nas100fut pooled@30 | +92.5 | [-339.4 .. 892.5] | [-264.6 .. 618.7] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 nas100fut pooled@50 | +48.5 | [-433.9 .. 947.8] | [-545.1 .. 663.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 nas100fut tod@30 | +42.8 | [-450.3 .. 879.9] | [-156.9 .. 612.3] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 nas100fut tod@50 | +61.4 | [-622.6 .. 893.9] | [-421.1 .. 719.2] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 nas100fut joint@50 | +85.6 | [-430.2 .. 881.2] | [-335.8 .. 524.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF nas100fut pooled@30 | +120.3 | [-339.4 .. 892.5] | [-264.6 .. 618.7] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF nas100fut pooled@50 | +127.8 | [-433.9 .. 947.8] | [-545.1 .. 663.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF nas100fut tod@30 | +136.5 | [-450.3 .. 879.9] | [-156.9 .. 612.3] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF nas100fut tod@50 | +191.4 | [-622.6 .. 893.9] | [-421.1 .. 719.2] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF nas100fut joint@50 | +192.2 | [-430.2 .. 881.2] | [-335.8 .. 524.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 us30fut pooled@30 | +12.3 | [-69.9 .. 305.8] | [-78.2 .. 255.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 us30fut pooled@50 | +182.7 | [-381.2 .. 507.6] | [-250.8 .. 573.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 us30fut tod@30 | +134.7 | [-315.2 .. 408.8] | [-170.9 .. 423.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 us30fut tod@50 | +327.3 | [-460.0 .. 351.3] | [-191.6 .. 640.6] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6 us30fut joint@50 | +121.4 | [-323.1 .. 240.6] | [-112.9 .. 331.3] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF us30fut pooled@30 | -34.2 | [-69.9 .. 305.8] | [-78.2 .. 255.8] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF us30fut pooled@50 | +136.2 | [-381.2 .. 507.6] | [-250.8 .. 573.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF us30fut tod@30 | +88.1 | [-315.2 .. 408.8] | [-170.9 .. 423.1] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF us30fut tod@50 | +178.9 | [-460.0 .. 351.3] | [-191.6 .. 640.6] | below/inside | below/inside | no |
| min-vol gate net delta vs band max | R-SCALP-H6-REF us30fut joint@50 | +73.6 | [-323.1 .. 240.6] | [-112.9 .. 331.3] | below/inside | below/inside | no |
| R-OP2 median gap vs null p95 | uk100fut | +0.60 | p95 0.36 | p95 0.38 | clears | clears | no |
| R-OP2 median gap vs null p95 | ger40fut | +1.08 | p95 0.67 | p95 0.75 | clears | clears | no |
| R-OP2 median gap vs null p95 | nas100fut | +2.13 | p95 3.38 | p95 3.06 | no | no | no |
| R-OP2 median gap vs null p95 | us30fut | +6.38 | p95 1.60 | p95 1.46 | clears | clears | no |
