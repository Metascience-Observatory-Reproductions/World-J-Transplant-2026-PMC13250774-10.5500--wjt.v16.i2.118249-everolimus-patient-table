"""Regenerate Table 1 of Pahari & Pahari (2026) from one seeded NumPy (legacy) stream.

One program, one seed, draws in the order the stream positions imply:

    np.random.seed(42)
    age       = np.random.randint(21, 70, 36)
    gender    = shuffle(['Male'] * 26 + ['Female'] * 10)   # consumes 49 words; not claimed
    diabetes  = np.random.rand(36) < 0.5          # 'Yes' when True
    time      = np.random.uniform(1, 3, 36)       # printed to 1 decimal
    cr_before = np.random.normal(1.45, 0.46, 36)  # printed to 2 decimals
    cr_after  = np.random.normal(1.38, 0.39, 36)  # printed to 2 decimals

Every cell is compared with table1.csv (the published values). compare.csv gets, per column,
published / generated / diff (published - generated; blank for text). Cells that do not
equal the generated value are listed in EXPECTED_NOT_REPRODUCED; the script exits non-zero if
the set of non-matching cells differs from that list in either direction.
Only NumPy is needed.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Patient rows (KT-nn) whose published cell is not equal to the generated value.
EXPECTED_NOT_REPRODUCED = {
    'Age': [],
    'Gender': [9, 11, 13, 20, 22, 24, 25, 29],
    'Pre-transplant diabetes': [1, 4],
    'Time from KT to switch (years)': [10, 29],
    'Cr before switch (mg/dL)': [19],
    'Cr 1 month after (mg/dL)': [1, 3, 4, 5, 6, 33, 35],
}

N = 36
np.random.seed(42)
age = np.random.randint(21, 70, N)
gender_arr = np.array(['Male'] * 26 + ['Female'] * 10)
np.random.shuffle(gender_arr)
u_diab = np.random.rand(N)
diabetes = np.where(u_diab < 0.5, 'Yes', 'No')
time_kt = np.random.uniform(1, 3, N)
cr_before = np.random.normal(1.45, 0.46, N)
cr_after = np.random.normal(1.38, 0.39, N)

# column name -> (generated values, kind, half rounding step)
GEN = {
    'Age': (age, 'int', 0.0),
    'Gender': (gender_arr, 'text', None),
    'Pre-transplant diabetes': (diabetes, 'text', None),
    'Time from KT to switch (years)': (time_kt, 'num', 0.05),
    'Cr before switch (mg/dL)': (cr_before, 'num', 0.005),
    'Cr 1 month after (mg/dL)': (cr_after, 'num', 0.005),
}

rows = list(csv.DictReader(open(HERE / 'table1.csv', encoding='utf-8')))
assert len(rows) == N
out = [{'Patient ID': r['Patient ID']} for r in rows]
fails = {c: [] for c in GEN}
claimed = reproduced = 0
for col, (gen, kind, half) in GEN.items():
    for i, r in enumerate(rows):
        pub = r[col]
        g = gen[i]
        if kind == 'text':
            ok = pub == str(g)
            out[i][f'{col}_published'] = pub
            out[i][f'{col}_generated'] = str(g)
            out[i][f'{col}_diff'] = ''
            if col == 'Pre-transplant diabetes':
                out[i][f'{col}_draw'] = repr(float(u_diab[i]))
        else:
            p = float(pub)
            g = float(g)
            d = p - g
            if kind == 'int':
                d = int(d)
            ok = abs(d) <= half + 1e-9
            out[i][f'{col}_published'] = pub
            out[i][f'{col}_generated'] = str(int(g)) if kind == 'int' else repr(g)
            out[i][f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        if not ok:
            fails[col].append(i + 1)

NOT_CLAIMED = ('Gender',)   # 28 of 36 equal, but the evidence for the recipe is weak (README, "Not explained")
for col, bad in fails.items():
    note = ' (not claimed)' if col in NOT_CLAIMED else ''
    if col not in NOT_CLAIMED:
        claimed += N - len(EXPECTED_NOT_REPRODUCED[col])
        reproduced += N - len(bad)
    print(f'{col}: {N - len(bad)} of {N} cells equal the generated value; not equal: {bad}{note}')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

if fails != EXPECTED_NOT_REPRODUCED:
    print('MISMATCH between the cells that differ and EXPECTED_NOT_REPRODUCED:')
    for c in GEN:
        print(' ', c, 'found', fails[c], 'expected', EXPECTED_NOT_REPRODUCED[c])
    sys.exit(1)
listed = sum(len(v) for c, v in EXPECTED_NOT_REPRODUCED.items() if c not in NOT_CLAIMED)
print(f'{reproduced} of {claimed} claimed cells reproduced ({listed} further cells of {5 * N} claimed-column cells listed as not reproduced; Gender not claimed).')
