# Reproducing data in "Efficacy and safety of low-dose everolimus and tacrolimus in kidney transplant recipients: A retrospective study" with a random number generator

**Summary**

- 168 cells of Table 1 (36 kidney-transplant recipients) are reproduced exactly by one seeded NumPy (legacy `RandomState`) program with seed 42: all 36 ages, 34 of 36 diabetes entries, 34 of 36 "Time from KT to switch" values, 35 of 36 "Cr before switch" values and 29 of 36 "Cr 1 month after" values.
- The draws are consecutive blocks of one stream: age, diabetes, time, then the two creatinine columns.
- The paper presents Table 1 as "Demographic data and timing of everolimus switch and creatinine results" from "medical records". It does not say the values were simulated.
- The Results text gives creatinine as "1.45 ± 0.46 mg/dL and 1.38 ± 0.39 mg/dL", equal to the `loc` and `scale` of the two normal draws; the printed values themselves have means 1.444 and 1.378 (SD 0.457 and 0.353).
- 12 cells in these columns differ from the generated values; seven of them, in "Cr 1 month after", by about +0.2, -0.2 or +0.4 mg/dL.

## Paper

Dilip Kumar Pahari, Hirak Pahari. "Efficacy and safety of low-dose everolimus and tacrolimus in kidney transplant recipients: A retrospective study". *World Journal of Transplantation* 2026; 16(2): 118249.
DOI: [10.5500/wjt.v16.i2.118249](https://doi.org/10.5500/wjt.v16.i2.118249). Europe PMC: [PMC13250774](https://europepmc.org/article/PMC/PMC13250774).

## Table

Table 1 lists, for 36 patients (KT-01 to KT-36): age, gender, pre-transplant diabetes, time from kidney transplantation to the everolimus switch (years), and serum creatinine before and one month after the switch (mg/dL). The caption is "Demographic data and timing of everolimus switch and creatinine results".

What the paper says about the data:

- Methods: "The data were obtained from the medical records of patients who had undergone KT and were initially treated with MMF + steroid + CNI (Tac) post-transplantation."
- Results: "Of the total study population, 72% (n = 26) were males. The demographic details are summarized in Table 1. Data from all 36 patients were included in the statistical analysis."
- Data sharing statement: "The data of this study is available on request from the corresponding author or first author."

## Finding

A program of this form reproduces the table (`replay.py`; the authors' own code is not known):

```python
import numpy as np
np.random.seed(42)
age       = np.random.randint(21, 70, 36)
gender    = np.array(['Male'] * 26 + ['Female'] * 10); np.random.shuffle(gender)   # not claimed
diabetes  = np.where(np.random.rand(36) < 0.5, 'Yes', 'No')
time_kt   = np.round(np.random.uniform(1, 3, 36), 1)       # Time from KT to switch (years)
cr_before = np.round(np.random.normal(1.45, 0.46, 36), 2)  # Cr before switch (mg/dL)
cr_after  = np.round(np.random.normal(1.38, 0.39, 36), 2)  # Cr 1 month after (mg/dL)
```

- Row k of each column is the k-th draw of its block; ages are integers 22-69, time is uniform on 1-3 years.
- The blocks follow each other in the seed-42 stream with no gap, so one program drew them in this order. The screen flagged only the three right-hand columns (95 cells); age, diabetes and further rows of "Cr 1 month after" were found by extending the stream.

Run `python replay.py`. It prints, as its last line:

`168 of 168 claimed cells reproduced (12 further cells of 180 claimed-column cells listed as not reproduced; Gender not claimed).`

## Published vs generated values

Generated values are rounded as printed. Printed values are the generated values rounded to the printed precision. A `*` marks a cell that differs (rows shown: KT-01 and every row with a difference in these columns, plus the last). All 36 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">Patient ID</th><th colspan="2">Age</th><th colspan="2">Pre-transplant diabetes</th><th colspan="2">Time from KT to switch (years)</th><th colspan="2">Cr before switch (mg/dL)</th><th colspan="2">Cr 1 month after (mg/dL)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>KT-01</td><td>59</td><td>59</td><td>Yes</td><td>No*</td><td>2.5</td><td>2.5</td><td>1.13</td><td>1.13</td><td>1.22</td><td>1.42*</td></tr>
<tr><td>KT-03</td><td>35</td><td>35</td><td>No</td><td>No</td><td>2.8</td><td>2.8</td><td>1.27</td><td>1.27</td><td>0.98</td><td>0.78*</td></tr>
<tr><td>KT-04</td><td>63</td><td>63</td><td>Yes</td><td>No*</td><td>1.9</td><td>1.9</td><td>0.78</td><td>0.78</td><td>1.21</td><td>1.41*</td></tr>
<tr><td colspan="11">&hellip;</td></tr>
<tr><td>KT-10</td><td>31</td><td>31</td><td>Yes</td><td>Yes</td><td>0.8</td><td>2.0*</td><td>1.26</td><td>1.26</td><td>1.25</td><td>1.25</td></tr>
<tr><td colspan="11">&hellip;</td></tr>
<tr><td>KT-19</td><td>44</td><td>44</td><td>Yes</td><td>Yes</td><td>2.8</td><td>2.8</td><td>0.60</td><td>0.57*</td><td>0.90</td><td>0.90</td></tr>
<tr><td colspan="11">&hellip;</td></tr>
<tr><td>KT-29</td><td>45</td><td>45</td><td>Yes</td><td>Yes</td><td>0.8</td><td>2.3*</td><td>1.81</td><td>1.81</td><td>2.11</td><td>2.11</td></tr>
<tr><td colspan="11">&hellip;</td></tr>
<tr><td>KT-33</td><td>48</td><td>48</td><td>Yes</td><td>Yes</td><td>2.8</td><td>2.8</td><td>1.72</td><td>1.72</td><td>1.40</td><td>1.00*</td></tr>
<tr><td colspan="11">&hellip;</td></tr>
<tr><td>KT-35</td><td>35</td><td>35</td><td>Yes</td><td>Yes</td><td>2.6</td><td>2.6</td><td>0.99</td><td>0.99</td><td>2.03</td><td>1.83*</td></tr>
<tr><td>KT-36</td><td>67</td><td>67</td><td>Yes</td><td>Yes</td><td>2.8</td><td>2.8</td><td>1.19</td><td>1.19</td><td>1.06</td><td>1.06</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Contiguous stream.** Age uses words 0-51 of the seed-42 stream, the Gender step 51-100, diabetes 100-172, time 172-244, Cr before 244-336, Cr 1 month after 336-436. Nothing is left over between blocks.
2. **Age range.** `randint(21, hi)` matches all 36 ages for `hi` = 70, 71 and 72, not for 66-69 or 73-75.
3. **Diabetes threshold.** 34 of 36 rows agree for any threshold between 0.389 and 0.543. In 20,000 random relabellings (21 "Yes", best threshold each time) none reached 34.
4. **Cr 1 month after: the seven differing rows** (KT-01, 03, 04, 05, 06, 33, 35). Published minus generated is -0.199, +0.205, -0.197, +0.204, +0.195, +0.400, +0.198. Adding -0.2, +0.2, -0.2, +0.2, +0.2, +0.4, +0.2 to the generated value gives each printed value.
5. **Cr before: KT-19.** Printed 0.60, generated 0.5674. It is the only generated value below 0.60, and `max(generated, 0.60)` gives the printed value.
6. **Time: KT-10 and KT-29** print 0.8; the generated values are 1.988 and 2.267. The other 34 printed values lie between 1.1 and 2.9, and the generator's range is 1-3.
7. **Summaries.** The Results text gives 1.45 ± 0.46 and 1.38 ± 0.39 (the generator parameters). Table 2 gives 1.44 (SD 0.46) and 1.38 (SD 0.35), matching the printed columns (1.4444, 0.4575; 1.3775, 0.3529). A paired t-test on the printed columns gives p = 0.475, the value in Table 2. The unedited generated draws give mean 1.4427 (SD 0.4589) and 1.3554 (SD 0.3559), p = 0.365.
8. **Denominators.** The abstract's side-effect percentages (47.1%, 32.4%, 20.6%, 5.9%) equal 16, 11, 7 and 2 patients out of 34. The Results give 26, 11, 7 and 2 patients of n = 36. The Discussion gives P = 0.20 for the creatinine change, Table 2 gives 0.475, and the Abstract and Discussion call the decrease significant.

## Not explained

- **Gender (not claimed).** A shuffle of 26 Male and 10 Female entries beginning at word 51 uses exactly the 49 words that end where the diabetes draws begin, and equals the published column in 28 of 36 rows (rows 9, 11, 13, 20, 22, 24, 25, 29 differ). The match is only modestly better than chance (22 men in common where 18.8 is expected, p = 0.014), so the recipe for this column is not established.
- **Differing cells** listed in observations 4-6, and diabetes for KT-01 and KT-04 (printed Yes; draws 0.970 and 0.895). Possible explanations include edits to selected rows, a different rule for those rows, or a step applied after drawing; this repository cannot tell which.
- The `randint` upper bound (70-72) and the diabetes threshold are not uniquely determined.
- Tables 2-5 are summaries with no patient-level data, so no stream position could be tested.

## Open checks

- The patient-level records are "available on request"; the authors have not been asked.
- A brief web search found no dissertation, preprint or conference version of this table.

## Technical notes

- Positions are 32-bit words of the seed-42 Mersenne Twister. A double uses 2 words; `randint(21, 70)` uses masked rejection (1 word per accepted draw, more when rejected); the legacy normal generator uses the polar method (pairs of doubles, with rejection).
- The screen labels the blocks `numpy_legacy:uniform` (draws 86-121) and `numpy_legacy:normal:even` (draws 92-127 and 128-163). Normal draw 92 begins at word 240; the pair at words 240-244 is rejected, so starting at word 244 gives the same values (checked in `checks.py`).

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 1, column 'Cr before switch (mg/dL)' | `np.random.seed(42)`, then `np.random.normal(1.45, 0.46, 128)` | — | 92–127 | 35 of 35 |
| F1B2 | Table 1, column 'Time from KT to switch (years)' | `np.random.seed(42)`, then `1 + 2 * np.random.random_sample(122)` | `rng(42)`, then `1 + 2 * rand(122, 1)` | 86–121 | 34 of 34 |
| F1B3 | Table 1, column 'Cr 1 month after (mg/dL)' | `np.random.seed(42)`, then `np.random.normal(1.38, 0.39, 160)` | — | 134–159 | 26 of 26 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table1.csv` | Table 1 as published (transcribed from the article XML and checked against the PDF) |
| `replay.py` | regenerates the cells with NumPy, compares every cell, writes `compare.csv`; exits non-zero on an unexpected mismatch |
| `compare.csv` | published, generated and diff for every cell |
| `checks.py` | stream layout, thresholds, differing rows, recomputed summaries |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated.** None in the article.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
