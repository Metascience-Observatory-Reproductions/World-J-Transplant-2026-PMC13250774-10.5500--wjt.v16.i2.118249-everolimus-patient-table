"""Consistency checks for the Table 1 reproduction. Needs NumPy and SciPy; no random generator
is used to *judge* anything except where a check says so (checks 1-3 and 9 replay the stream).
Run: python checks.py
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table1.csv', encoding='utf-8')))
N = len(rows)
age = np.array([int(r['Age']) for r in rows])
male = np.array([r['Gender'] == 'Male' for r in rows])
diab = np.array([r['Pre-transplant diabetes'] == 'Yes' for r in rows])
tm = np.array([float(r['Time from KT to switch (years)']) for r in rows])
crb = np.array([float(r['Cr before switch (mg/dL)']) for r in rows])
cra = np.array([float(r['Cr 1 month after (mg/dL)']) for r in rows])


def words_used(fn, start=0):
    """32-bit words consumed by fn(rs), counting from word `start` of the seed-42 stream."""
    bg = np.random.MT19937()
    bg._legacy_seeding(42)
    if start:
        bg.random_raw(start)
    rs = np.random.RandomState(bg)
    p0 = rs.get_state()[2]
    out = fn(rs)
    return out, (rs.get_state()[2] - p0) % 624


def rs_at(word):
    bg = np.random.MT19937()
    bg._legacy_seeding(42)
    if word:
        bg.random_raw(word)
    return np.random.RandomState(bg)


print('1. Stream layout (32-bit words of the seed-42 Mersenne Twister)')
pos = 0
steps = [
    ('Age: randint(21, 70, 36)', lambda r: r.randint(21, 70, N)),
    ('Gender: shuffle of 26 Male + 10 Female', lambda r: (lambda a: (r.shuffle(a), a)[1])(np.array([1] * 26 + [0] * 10))),
    ('Diabetes: rand(36)', lambda r: r.random_sample(N)),
    ('Time from KT: uniform(1, 3, 36)', lambda r: r.uniform(1, 3, N)),
]
for name, fn in steps:
    out, n = words_used(fn, pos)
    print(f'   words {pos:>3}-{pos + n:<3} {name}')
    pos += n
print(f'   time block ends at word {pos}; the normal draws start there.')
z, n = words_used(lambda r: r.standard_normal(36), pos)
ref = np.random.RandomState(42).standard_normal(200)
print(f'   first normal at word {pos} equals standard-normal stream index 92 (index 92 starts at word 240, '
      f'the pair at words 240-244 is rejected by the polar method): {np.allclose(z, ref[92:128])}')
print(f'   Cr before: words {pos}-{pos + n}')
pos += n
z, n = words_used(lambda r: r.standard_normal(36), pos)
print(f'   Cr 1 month after: words {pos}-{pos + n}; equals standard-normal stream index 128-163: {np.allclose(z, ref[128:164])}')

print('\n2. Age upper bound: which randint(21, hi, 36) reproduce all 36 ages')
for hi in range(66, 76):
    a = rs_at(0).randint(21, hi, N)
    print(f'   hi={hi}: {int((a == age).sum())} of 36')

print('\n3. Gender: shuffle of 26 Male + 10 Female, from word 51')
r = rs_at(51)
base = np.array([1] * 26 + [0] * 10)
r.shuffle(base)
agree = int(((base == 1) == male).sum())
print(f'   published equals generated in {agree} of 36 rows; published males {int(male.sum())}, generated males {int(base.sum())}')
print(f'   rows that differ: {[i + 1 for i in range(N) if (base[i] == 1) != male[i]]}')
both_male = int((male & (base == 1)).sum())
hg = stats.hypergeom(N, int(base.sum()), int(male.sum()))
print(f'   males in both: {both_male} (expected {hg.mean():.1f}, SD {hg.std():.2f} for two random 26-male labellings); '
      f'chance of >= {both_male}: {hg.sf(both_male - 1):.3f}')
print('   weak on its own, so Gender is not claimed; the 49 words used by the shuffle end exactly where the diabetes draws begin (word 100).')

print('\n4. Diabetes: draws rand(36) from word 100, "Yes" when the draw is below a threshold')
u = rs_at(100).random_sample(N)
bad = [1, 4]
ok = np.ones(N, bool)
ok[[b - 1 for b in bad]] = False
lo = u[diab & ok].max()
hi = u[~diab & ok].min()
print(f'   all 34 other rows agree for any threshold in ({lo:.3f}, {hi:.3f}]; replay.py uses 0.5')
print(f'   rows 1 and 4: published Yes, draws {u[0]:.3f} and {u[3]:.3f}')
print(f'   published Yes {int(diab.sum())}; Yes among generated with threshold 0.5: {int((u < 0.5).sum())}')

rng = np.random.default_rng(0)
order = np.argsort(u)
lab = diab[order]
best_obs = max(max(int((lab[:k]).sum() + (~lab[k:]).sum()), int((~lab[:k]).sum() + (lab[k:]).sum())) for k in range(N + 1))
cnt = 0
T = 20000
for _ in range(T):
    l = rng.permutation(lab)
    b = max(max(int(l[:k].sum() + (~l[k:]).sum()), int((~l[:k]).sum() + l[k:].sum())) for k in range(N + 1))
    cnt += b >= best_obs
print(f'   best threshold agreement {best_obs} of 36; in {T} random relabellings (21 Yes) with the best threshold chosen each time, >= {best_obs}: {cnt}')

print('\n5. Cr 1 month after: published minus generated for the 7 rows that differ')
z = np.random.RandomState(42).standard_normal(164)
gen_a = 1.38 + 0.39 * z[128:164]
gen_b = 1.45 + 0.46 * z[92:128]
for i in [1, 3, 4, 5, 6, 33, 35]:
    d = cra[i - 1] - gen_a[i - 1]
    best = min((-0.2, 0.2, 0.4), key=lambda k: abs(d - k))
    hit = round(gen_a[i - 1] + best, 2) == cra[i - 1] or abs(round(gen_a[i - 1] + best, 2) - cra[i - 1]) < 1e-9
    print(f'   KT-{i:02d}: published {cra[i - 1]:.2f}, generated {gen_a[i - 1]:.4f}, difference {d:+.3f}; '
          f'generated {best:+.1f} rounds to the published value: {hit}')

print('\n6. Cr before switch, KT-19')
print(f'   published {crb[18]:.2f}, generated {gen_b[18]:.4f}; generated values below 0.60: {int((gen_b < 0.6).sum())} (only KT-19);'
      f' max(generated, 0.60) rounds to the published value: {round(max(gen_b[18], 0.6), 2) == crb[18]}')

print('\n7. Time from KT to switch: generated range is [1, 3)')
gen_t = 1 + 2 * rs_at(172).random_sample(N)
print(f'   published values below 1.0: {[(i + 1, tm[i]) for i in range(N) if tm[i] < 1]}; '
      f'generated for those rows: {[round(gen_t[i], 3) for i in range(N) if tm[i] < 1 and i + 1 in (10, 29)]}')
print(f'   published 0.8 at KT-10 and KT-29 only; the other 34 values lie between {np.delete(tm, [9, 28]).min()} and {np.delete(tm, [9, 28]).max()}')

print('\n8. Summaries in the paper versus Table 1 and the generator')
print(f'   Table 1 Cr before: mean {crb.mean():.4f}, SD {crb.std(ddof=1):.4f}; Table 2 "Before everolimus" 1.44, 0.46; text 1.45 +- 0.46 (generator parameters 1.45, 0.46)')
print(f'   Table 1 Cr after:  mean {cra.mean():.4f}, SD {cra.std(ddof=1):.4f}; Table 2 "post one month" 1.38, 0.35; text 1.38 +- 0.39 (generator parameters 1.38, 0.39)')
print(f'   unedited generated draws: Cr before mean {gen_b.mean():.4f} SD {gen_b.std(ddof=1):.4f}; Cr after mean {gen_a.mean():.4f} SD {gen_a.std(ddof=1):.4f}')
t = stats.ttest_rel(crb, cra)
print(f'   paired t-test on the published columns: t = {t.statistic:.3f}, p = {t.pvalue:.3f} (Table 2 prints 0.475; Discussion prints P = 0.20)')
t2 = stats.ttest_rel(gen_b, gen_a)
print(f'   paired t-test on unedited generated draws: p = {t2.pvalue:.3f}')
print(f'   decrease of the mean: {100 * (crb.mean() - cra.mean()) / crb.mean():.1f}% from Table 1; {100 * (1.45 - 1.38) / 1.45:.1f}% from the text means 1.45 and 1.38 (text: 5.2%)')
print(f'   males in Table 1: {int(male.sum())} ({100 * male.mean():.1f}%; text: 72%, n = 26). Age {age.min()}-{age.max()}, mean {age.mean():.1f}. Diabetes Yes: {int(diab.sum())}')

print('\n9. Denominators in the abstract and Results')
for k, pct in ((16, 47.1), (11, 32.4), (7, 20.6), (2, 5.9)):
    print(f'   {k}/34 = {100 * k / 34:.1f}% (abstract {pct}%); {k}/36 = {100 * k / 36:.1f}%')
print('   Results text: 26 patients vomiting, 11 diarrhea, 7 urinary tract infection, 2 anemia of n = 36 (and Methods: 70 recruited, 34 excluded)')
print(f'   Table 4: 16+1+7 = {16 + 1 + 7} (24 shown), 0+1+12 = {0 + 1 + 12} (13 shown); 24/36 = {100 * 24 / 36:.1f}%, 13/36 = {100 * 13 / 36:.1f}%')
