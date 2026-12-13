# SPARKLE & Alzette Boolean Circuits: Sparkle256 (33,281 Gates, 4,960 ANDs, GD=412), Sparkle384 (55,089 Gates, 8,184 ANDs, GD=463), Sparkle512 (80,257 Gates, 11,904 ANDs, GD=506) & Alzette

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25140696.svg)](https://doi.org/10.5281/zenodo.25140696)

Twenty-nine verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero constant-`1` wire, zero dead gates**) implementing the complete **SPARKLE** permutation family (`Sparkle256`, `Sparkle384`, `Sparkle512` — both **big** and **slim** step counts used in the NIST Lightweight Cryptography finalist suites **Schwaemm** AEAD and **Esch** hashing) and the standalone 64-bit **Alzette** ARX-box (Christof Beierle, Alex Biryukov, Luan Cardoso dos Santos, Johann Großschädl, Léo Perrin, Aleksei Udovenko, Vesselin Velichkov, & Qingju Wang, ToSC 2020 & CRYPTO 2020):

- **Sparkle256-big (`256 -> 256`, 10 steps — Schwaemm128-128):**
  - **`min_gate`**: **`33,281` gates (`4,960` ANDs, `0` NOT)** — **`-80.5%`** ANDs (`5.13x` fewer) and **`-44.1%`** total gates vs. Kalikinkar Mandal's published UNB NIST-LWC CBMC-GC circuit (`59,588`g, `25,440`A, `2,788` INV, `GD = 568`, `AD = 200`).
  - **`min_ad_compact`**: **`53,936` gates (`23,520` ANDs, `0` NOT, `GD = 511`, `AD = 200`)** — strictly improves on Mandal's CBMC-GC circuit on **all five metrics simultaneously** (`-9.5%` gates, `-7.5%` ANDs, `0` vs `2,788` NOTs, `-10.0%` GD, matching `AD = 200`).
  - **`min_ad` & `min_gd`**: **`GD = 426`** at exact **`AD = 200`** (`-25.0%` GD vs. Mandal) and **`GD = 412`** (`-27.5%` GD vs. Mandal).
- **Sparkle384-big (`384 -> 384`, 11 steps — Schwaemm256-128, Schwaemm192-192, Esch256):**
  - From **`55,089` gates (`8,184` ANDs, `-80.5%` ANDs vs. Mandal's `41,976`)** through **`min_ad_compact`** (**`89,160`g, `38,808`A, `GD = 572`, `AD = 220`**, strictly beating Mandal's `98,422`g / `41,976`A / `4,526` INV / `GD = 630` on all five metrics) down to **`GD = 480`** (`AD = 220`) and **`GD = 463`** (`-26.5%` GD vs. Mandal).
- **Sparkle512-big (`512 -> 512`, 12 steps — Schwaemm256-256, Esch384):**
  - From **`80,257` gates (`11,904` ANDs, `-80.5%` ANDs vs. Mandal's `61,056`)** through **`min_ad_compact`** (**`129,808`g, `56,448`A, `GD = 625`, `AD = 240`**, strictly beating Mandal's `143,524`g / `61,056`A / `6,820` INV / `GD = 740` on all five metrics) down to **`GD = 523`** (`AD = 240`) and **`GD = 506`** (`-31.6%` GD vs. Mandal).
- **Slim permutations & standalone Alzette:** Complete Pareto frontiers for **`Sparkle256-slim`** (7 steps, from `23,297`g / `3,472`A to `GD = 289`), **`Sparkle384-slim`** (7 steps, from `35,057`g / `5,208`A to `GD = 295`), **`Sparkle512-slim`** (8 steps, from `53,505`g / `7,936`A to `GD = 338`), and standalone 64-bit **`Alzette`** (`c0 = 0xB7E15162`, from `744`g / `124`A to `GD = 39`, `AD = 20`).

## Complete Circuit Table (`0` NOT, `0` dead gates)

All circuit metrics below are generated programmatically from `circuits/index.json`; published CBMC-GC baselines are parsed directly from Kalikinkar Mandal's UNB NIST-LWC circuit archive (`cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`):

| Circuit | I/O Bits | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Notes |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`alzette_min_gate`** | `64 -> 64` | **744** | **124** | 492 | 128 | **0** | **247** | **80** | Exact `4 x 31 = 124` ANDs (`186` gates/subround, `0` extra gates for `c0`) |
| **`alzette_balanced_bk`** | `64 -> 64` | **1,008** | **420** | 460 | 128 | **0** | **67** | **32** | Brent-Kung 32-bit prefix adders (`105` ANDs/addition) |
| **`alzette_min_ad_compact`** | `64 -> 64` | **1,260** | **588** | 544 | 128 | **0** | **48** | **20** | Sparse Offset-1 `AD = 5` prefix adders (`147` ANDs/addition, `4 x 5 = 20` AD) |
| **`alzette_min_ad`** | `64 -> 64` | **1,959** | **1,002** | 889 | 68 | **0** | **40** | **20** | Arrival-aware prefix trees + carry-last `y` (`GD = 40` at exact `AD = 20`) |
| **`alzette_min_gd`** | `64 -> 64` | **1,929** | **981** | 880 | 68 | **0** | **39** | **21** | Asymmetric prefix trees + carry-last `y` (`GD = 39`, `AD = 21`) |
| *Sparkle256-big, 10 steps (Mandal UNB CBMC-GC, `sparkle256_perm_circ.txt`)* | `256 -> 256` | 59,588 | 25,440 | 31,360 | 0 | 2,788 | 568 | 200 | Published NIST LWC Bristol baseline (`AND/XOR/INV`) |
| **`sparkle256_big_min_gate`** | `256 -> 256` | **33,281** | **4,960** | 23,099 | 5,222 | **0** | **2,114** | **665** | Exact `160 x 31 = 4,960` ANDs (-80.5% ANDs, -44.1% gates vs Mandal) |
| **`sparkle256_big_balanced_bk`** | `256 -> 256` | **43,856** | **16,800** | 21,834 | 5,222 | **0** | **674** | **311** | Brent-Kung adders (-34.0% ANDs, -26.4% gates vs Mandal) |
| **`sparkle256_big_min_ad_compact`** | `256 -> 256` | **53,936** | **23,520** | 25,194 | 5,222 | **0** | **511** | **200** | Strictly beats Mandal on all 5 metrics (-9.5% gates, -7.5% ANDs, -10.0% GD, `0` NOT, exact `AD = 200`) |
| **`sparkle256_big_min_ad`** | `256 -> 256` | **82,958** | **40,573** | 39,591 | 2,794 | **0** | **426** | **200** | Lowest GD at exact `AD = 200` (-25.0% GD vs Mandal) |
| **`sparkle256_big_min_gd`** | `256 -> 256` | **81,815** | **40,132** | 38,887 | 2,796 | **0** | **412** | **206** | Lowest Gate Depth (-27.5% GD vs Mandal; `5.13x` shallower than `min_gate`) |
| **`sparkle256_slim_min_gate`** | `256 -> 256` | **23,297** | **3,472** | 16,168 | 3,657 | **0** | **1,493** | **470** | 7-step Schwaemm128-128 slim permutation (`112 x 31 = 3,472` ANDs) |
| **`sparkle256_slim_min_ad_compact`** | `256 -> 256` | **37,760** | **16,464** | 17,639 | 3,657 | **0** | **358** | **140** | Compact `AD = 140` (`7 x 20` AD, `147` ANDs/addition) |
| **`sparkle256_slim_min_gd`** | `256 -> 256` | **57,333** | **28,118** | 27,252 | 1,963 | **0** | **289** | **144** | Lowest Gate Depth (`5.17x` shallower than `slim_min_gate`) |
| *Sparkle384-big, 11 steps (Mandal UNB CBMC-GC, `sparkle384_perm_circ.txt`)* | `384 -> 384` | 98,422 | 41,976 | 51,920 | 0 | 4,526 | 630 | 220 | Published NIST LWC Bristol baseline (`AND/XOR/INV`) |
| **`sparkle384_big_min_gate`** | `384 -> 384` | **55,089** | **8,184** | 37,817 | 9,088 | **0** | **2,331** | **730** | Exact `264 x 31 = 8,184` ANDs (-80.5% ANDs, -44.0% gates vs Mandal) |
| **`sparkle384_big_balanced_bk`** | `384 -> 384` | **72,528** | **27,720** | 35,720 | 9,088 | **0** | **751** | **342** | Brent-Kung adders (-34.0% ANDs, -26.3% gates vs Mandal) |
| **`sparkle384_big_min_ad_compact`** | `384 -> 384` | **89,160** | **38,808** | 41,264 | 9,088 | **0** | **572** | **220** | Strictly beats Mandal on all 5 metrics (-9.4% gates, -7.5% ANDs, -9.2% GD, `0` NOT, exact `AD = 220`) |
| **`sparkle384_big_min_ad`** | `384 -> 384` | **137,244** | **67,056** | 65,358 | 4,830 | **0** | **480** | **220** | Lowest GD at exact `AD = 220` (-23.8% GD vs Mandal) |
| **`sparkle384_big_min_gd`** | `384 -> 384` | **134,784** | **65,951** | 63,999 | 4,834 | **0** | **463** | **226** | Lowest Gate Depth (-26.5% GD vs Mandal; `5.03x` shallower than `min_gate`) |
| **`sparkle384_slim_min_gate`** | `384 -> 384` | **35,057** | **5,208** | 24,064 | 5,785 | **0** | **1,499** | **470** | 7-step Schwaemm256-128 / Schwaemm192-192 / Esch256 slim permutation (`168 x 31 = 5,208` ANDs) |
| **`sparkle384_slim_min_ad_compact`** | `384 -> 384` | **56,744** | **24,696** | 26,263 | 5,785 | **0** | **364** | **140** | Compact `AD = 140` (`7 x 20` AD, `147` ANDs/addition) |
| **`sparkle384_slim_min_gd`** | `384 -> 384` | **85,832** | **42,005** | 40,744 | 3,083 | **0** | **295** | **144** | Lowest Gate Depth (`5.08x` shallower than `slim_min_gate`) |
| *Sparkle512-big, 12 steps (Mandal UNB CBMC-GC, `sparkle512_perm_circ.txt`)* | `512 -> 512` | 143,524 | 61,056 | 75,648 | 0 | 6,820 | 740 | 240 | Published NIST LWC Bristol baseline (`AND/XOR/INV`) |
| **`sparkle512_big_min_gate`** | `512 -> 512` | **80,257** | **11,904** | 55,078 | 13,275 | **0** | **2,540** | **795** | Exact `384 x 31 = 11,904` ANDs (-80.5% ANDs, -44.1% gates vs Mandal) |
| **`sparkle512_big_balanced_bk`** | `512 -> 512` | **105,616** | **40,320** | 52,021 | 13,275 | **0** | **820** | **373** | Brent-Kung adders (-34.0% ANDs, -26.4% gates vs Mandal) |
| **`sparkle512_big_min_ad_compact`** | `512 -> 512` | **129,808** | **56,448** | 60,085 | 13,275 | **0** | **625** | **240** | Strictly beats Mandal on all 5 metrics (-9.6% gates, -7.5% ANDs, -15.5% GD, `0` NOT, exact `AD = 240`) |
| **`sparkle512_big_min_ad`** | `512 -> 512` | **199,344** | **97,271** | 95,124 | 6,949 | **0** | **523** | **240** | Lowest GD at exact `AD = 240` (-29.3% GD vs Mandal) |
| **`sparkle512_big_min_gd`** | `512 -> 512` | **196,571** | **96,166** | 93,452 | 6,953 | **0** | **506** | **247** | Lowest Gate Depth (-31.6% GD vs Mandal; `5.02x` shallower than `min_gate`) |
| **`sparkle512_slim_min_gate`** | `512 -> 512` | **53,505** | **7,936** | 36,717 | 8,852 | **0** | **1,708** | **535** | 8-step Schwaemm256-256 / Esch384 slim permutation (`256 x 31 = 7,936` ANDs) |
| **`sparkle512_slim_min_ad_compact`** | `512 -> 512` | **86,544** | **37,632** | 40,060 | 8,852 | **0** | **417** | **160** | Compact `AD = 160` (`8 x 20` AD, `147` ANDs/addition) |
| **`sparkle512_slim_min_gd`** | `512 -> 512` | **131,257** | **64,238** | 62,377 | 4,642 | **0** | **338** | **165** | Lowest Gate Depth (`5.05x` shallower than `slim_min_gate`) |

> **Scope and prior-art note:** Kalikinkar Mandal's UNB NIST-LWC CBMC-GC archive (`cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`) publishes Bristol-format circuits for `SPARKLE-256` (`sparkle256_perm_circ.txt`, verified identical to 10-step `Sparkle256-big`), `SPARKLE-384` (`sparkle384_perm_circ.txt`, 11-step `Sparkle384-big`), and `SPARKLE-512` (`sparkle512_perm_circ.txt`, 12-step `Sparkle512-big`). Neither the NIST Circuit Complexity Project (`usnistgov/Circuits`) nor the University of Bristol MPC-Circuits archive (`Bristol Fashion`) publishes SPARKLE or Alzette Boolean circuits, and Mandal's archive does not include the slim step variants or standalone Alzette. No claim of proven global gate-count or depth optimality is made.

## Algebraic Structure & Circuit Properties

1. **Zero-NOT Constant Folding (`0` NOT Gates, `0` Constant-`1` Wire):**
   In each Alzette subround $s = (x \boxplus \mathrm{ROR}_{32}(y, r))$, $y' = y \oplus \mathrm{ROR}_{32}(s, s')$, $x' = s \oplus c$, folding $c$ directly into the sum output flips `XOR` to `XNOR` on bits where $c_j = 1$ at `0` extra gates, and rewriting $y' = y \oplus \mathrm{ROR}_{32}(x', s') \oplus \mathrm{ROR}_{32}(c, s')$ folds $\mathrm{ROR}_{32}(c, s')$ into the `y'` update at `0` extra gates as well. For every step $i \ge 1$, the step constants $y_0 \leftarrow y_0 \oplus \mathrm{RCON}[i \bmod 8]$ and $y_1 \leftarrow y_1 \oplus i$ fold at `0` extra gates into the final XOR gates of the preceding step's linear layer $L_{2b}$. Only step $i = 0$ injects $\mathrm{RCON}[0]$ into primary input $y_0$ prior to branch 0's first addition: in `min_gate`, the 1-AND full-adder carry recurrence $c_{j+1} = a_j \oplus (p_j \land (a_j \oplus c_j))$ depends on $b_j$ solely through $p_j = a_j \oplus b_j \oplus K_j$, folding 31 of 32 bits of $\mathrm{ROR}_{32}(\mathrm{RCON}[0], 31)$ at `0` extra gates (requiring only a single extra XOR $a_0 \oplus (a_0 \land b_0)$ at bit 0); in prefix circuits, $a_j \land \overline{b_j} = a_j \oplus (a_j \land b_j)$ eliminates all `NOT` gates across the 17 set bits of $\mathrm{ROR}_{32}(\mathrm{RCON}[0], 31)$.
2. **Sparse Offset-1 Depth-5 32-Bit Prefix Adder (`147` ANDs, `136` XORs, `AD = 5`, `GD = 11`):**
   Because carry bit $c_{31}$ of a 32-bit addition has algebraic degree $32 = 2^5$, any 2-input Boolean circuit for 32-bit modular addition satisfies $\mathrm{AD} \ge 5$, and $2^5 - 1 = 31$ matches the 31 carry positions $0..30$ tightly. Partitioning $0..30$ into Offset-1 blocks $\{0\}, [1..2], [3..6], [7..14], [15..30]$ and retaining only the minimal depth-4 spine on $[0..14]$ (with depth-5 fill on non-spine bits) plus shared binary-tree merges on $[15..30]$ achieves exact $\mathrm{AD} = 5$ in **`147` ANDs and `283` total gates** per 32-bit addition — compared with `159` ANDs (`301` gates) for standard Shifted-Sklansky (the `159`-AND/addition count appearing in Mandal's CBMC-GC circuits: `160 × 159 = 25,440`, `264 × 159 = 41,976`, `384 × 159 = 61,056`). Across full `Sparkle256-big`, `Sparkle384-big`, and `Sparkle512-big`, this yields `min_ad_compact` circuits that simultaneously reduce total gates (`-9.4%` to `-9.6%`), AND gates (`-7.5%`), NOT gates (`-100%`), and Gate Depth (`-9.2%` to `-15.5%`) at identical multiplicative depth (`AD = 200 / 220 / 240`).
3. **Exact `31`-AND Ripple Decomposition (`min_gate`) & Compact Feistel Linear Layer $L_{2b}$:**
   Each 32-bit addition in `min_gate` uses the exact 1-AND full adder (`31` AND + `123` XOR = `154` gates), giving `124` ANDs (`744` gates) per Alzette box and exact `31 × 4 × b × steps` ANDs for every SPARKLE permutation (`4,960` / `8,184` / `11,904` ANDs on `Sparkle256/384/512-big`, `-80.5%` vs. Mandal). In the linear diffusion layer $L_{2b}$ ($b = 2h$), rewriting $\mathrm{ELL}(x) = \mathrm{ROR}_{32}(x \oplus (x \ll 16), 16)$ directly as $\mathrm{ELL}(x)[0..15] = x[16..31] \oplus x[0..15]$ and $\mathrm{ELL}(x)[16..31] = x[0..15]$ implements $\mathrm{ELL}$ in just `16` XOR gates with `0` delay on the upper half, yielding `352` / `544` / `736` total XOR gates per linear layer for $b = 4, 6, 8$.
4. **Carry-Last Reassociation & Asymmetric Prefix Trees (`min_ad`, `min_gd`):**
   In `min_ad` and `min_gd`, reassociating $y'_j = (y_j \oplus p_k) \oplus c_k$ whenever carry $c_k$ arrives after $\max(\mathrm{GD}(y_j), \mathrm{GD}(p_k))$ removes 1 gate-depth level per subround, while prefix trees aligned with the asymmetric arrival recurrence $\mathrm{GD}(G_{r:l}) = \max(\mathrm{GD}(G_{r:m+1}) + 1,\, \max(\mathrm{GD}(P_{r:m+1}), \mathrm{GD}(G_{m:l})) + 2)$ reach **`GD = 426 / 480 / 523`** at exact minimum `AD = 200 / 220 / 240` and **`GD = 412 / 463 / 506`** overall (`-26.5%` to `-31.6%` lower GD than Mandal).

## Specification & Bit-Order Convention

- **Parameters (Beierle et al., ToSC 2020; SPARKLE Reference Package v1.2.1):**
  - 32-bit branch/step constants `RCON[0..7]` = `0xB7E15162, 0xBF715880, 0x38B4DA56, 0x324E7738, 0xBB1185EB, 0x4F7C7B57, 0xCFBFA1C8, 0xC2B3293D`.
  - Alzette rotation pairs: `(31, 24), (17, 17), (0, 31), (24, 16)` (right-rotations on 32-bit words); standalone `alzette_*` circuits instantiate `c = RCON[0] = 0xB7E15162`.
  - Step counts: `Sparkle256` (`b = 4`, 256-bit state): `slim = 7`, `big = 10`; `Sparkle384` (`b = 6`, 384-bit state): `slim = 7`, `big = 11`; `Sparkle512` (`b = 8`, 512-bit state): `slim = 8`, `big = 12`.
- **Word & bit ordering:** Every 32-bit state word `state[0..2b-1]` (`(x_0, y_0, ..., x_{b-1}, y_{b-1})`) is ordered **LSB-first** (`bit 0` = `1 << 0`, `bit 31` = `1 << 31`), matching both `sparkle.c` little-endian memory layout and Kalikinkar Mandal's Bristol circuits: input wire `x{32*k + b + 1}` holds bit `b` of `state[k]`, and output wire `y{32*k + b + 1}` holds bit `b` of output `state'[k]`.

## Verification & Reproducibility

Every circuit is verified by the bundled zero-dependency Python verifier against official all-zero `test_sparkle` / `Alzette` KATs (including exact invertibility via `sparkle_inv`), `256` bitsliced test vectors per circuit (`7,424` total vector evaluations), exact gate/AND/XOR/XNOR/NOT/depth/dead-gate tallies, filename and `circuits/index.json` SHA-256 parity, and a last-gate must-fail mutation control:

```bash
sha256sum -c SHA256SUMS
python3 verify_sparkle_circuits.py
```

## References

- **C. Beierle, A. Biryukov, L. Cardoso dos Santos, J. Großschädl, L. Perrin, A. Udovenko, V. Velichkov, & Q. Wang** (2020), *Lightweight AEAD and Hashing using the Sparkle Permutation Family*, IACR Transactions on Symmetric Cryptology (ToSC), 2020(S1):208–261. DOI: `10.13154/tosc.v2020.iS1.208-261`.
- **C. Beierle, A. Biryukov, L. Cardoso dos Santos, J. Großschädl, L. Perrin, A. Udovenko, V. Velichkov, & Q. Wang** (2020), *Alzette: a 64-bit ARX-box (feat. CRAX and TRAX)*, Advances in Cryptology – CRYPTO 2020, Part III, LNCS 12172, pp. 419–448. DOI: `10.1007/978-3-030-56877-1_15`.
- **The SPARKLE Group** (2021), *SPARKLE NIST LWC Round 3 Reference Package v1.2.1*, `github.com/cryptolu/sparkle`.
- **K. Mandal**, *Boolean circuits for AE cores of NIST lightweight ciphers* (CBMC-GC / Bristol format), University of New Brunswick (`cs.unb.ca/~kmandal/nistlwc/lwc_circuit.html`).
- **J. Boyar, R. Peralta, & D. Pochuev** (2000), *On the multiplicative complexity of Boolean functions over the basis $(\wedge, \oplus, 1)$*, Theoretical Computer Science, 235(1):43–57.
- **R. P. Brent & H. T. Kung** (1982), *A Regular Layout for Parallel Adders*, IEEE Transactions on Computers, C-31(3):260–264.
- **J. Sklansky** (1960), *Conditional-Sum Addition Logic*, IRE Transactions on Electronic Computers, EC-9(2):226–231.

## License

MIT License — see [LICENSE](LICENSE).
