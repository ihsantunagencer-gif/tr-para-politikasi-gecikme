"""Tamamlayici dagitilmis gecikme regresyonlari (Newey-West standart hatalari).

Bagimli degisken: aylik C cekirdek enflasyon (piC, mevsimsellikten arindirilmis, log fark x 100).
Model A: piC ~ politika faizindeki degisimlerin gecikme gruplari toplamlari
Model B: piC ~ beklenen reel faizin gecikme grup ortalamalari + siki rejim kuklasi + etkilesimler
Model C: Model B + dolar kurundaki degisim (bu ay, 1 ve 2 ay once)
Calistirma: python 04_regresyon.py  (once 01_veri_hazirla.py calismis olmali)
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "analiz_tablosu.csv")
df["month"] = pd.PeriodIndex(df["month"], freq="M")
df = df.set_index("month")
df["dpol"] = df["policy_end"].diff()
r = df["real_exante_policy"]
GROUPS = [(0, 3), (4, 6), (7, 9), (10, 12)]
L_NW = 3  # Newey-West gecikme uzunlugu


def nw_ols(y, X, L=L_NW):
    n, k = X.shape
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    XtXi = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return b, V, r2, n


def wald(b, V, R):
    """H0: R b = 0. Ki-kare istatistigi ve p degeri."""
    R = np.atleast_2d(R)
    Rb = R @ b
    W = float(Rb @ np.linalg.inv(R @ V @ R.T) @ Rb)
    return W, R.shape[0], 1 - stats.chi2.cdf(W, R.shape[0])


def lincomb(b, V, w):
    w = np.asarray(w, float)
    est = w @ b
    se = np.sqrt(w @ V @ w)
    return est, se


def show(title, names, b, V, r2, n):
    se = np.sqrt(np.diag(V))
    print(f"\n=== {title}  (N={n}, R2={r2:.2f}, Newey-West L={L_NW}) ===")
    for nm, bb, ss in zip(names, b, se):
        lo, hi = bb - 1.96 * ss, bb + 1.96 * ss
        star = "*" if lo > 0 or hi < 0 else " "
        print(f"{nm:34s} {bb:7.3f} ({ss:5.3f})  [{lo:7.3f}, {hi:7.3f}] {star}")


# ---------------- Model A ----------------
D = pd.DataFrame(index=df.index)
for a, c in GROUPS:
    D[f"dpol_{a}_{c}"] = sum(df["dpol"].shift(l) for l in range(a, c + 1))
D["y"] = df["piC"]
d = D.dropna()
X = np.column_stack([np.ones(len(d))] + [d[c].values for c in D.columns[:-1]])
bA, VA, r2A, nA = nw_ols(d["y"].values, X)
show("A) piC ~ faiz degisimleri", ["sabit"] + [f"faiz degisimi {a}-{c}" for a, c in GROUPS], bA, VA, r2A, nA)
W, q, p = wald(bA, VA, np.eye(5)[1:])
print(f"Tum faiz gecikmeleri birlikte 0 mi? Wald={W:.2f}, sd={q}, p={p:.3f}")
print("Orneklem:", d.index.min(), "-", d.index.max())

# ---------------- Model B ----------------
D = pd.DataFrame(index=df.index)
for a, c in GROUPS:
    D[f"r_{a}_{c}"] = sum(r.shift(l) for l in range(a, c + 1)) / (c - a + 1)
tight = (df.index >= pd.Period("2023-06", "M")).astype(float)
D["tight"] = tight
for a, c in GROUPS:
    D[f"rx_{a}_{c}"] = D[f"r_{a}_{c}"] * tight
D["y"] = df["piC"]
names = (["sabit"] + [f"reel faiz {a}-{c}" for a, c in GROUPS] + ["siki rejim kuklasi"]
         + [f"x siki {a}-{c}" for a, c in GROUPS])


def report_regime(b, V, k):
    """k = toplam katsayi sayisi. Indeksler: 1-4 reel faiz, 5 kukla, 6-9 etkilesim."""
    W, q, p = wald(b, V, np.eye(k)[6:10])
    print(f"Rejim farki (4 etkilesim birlikte 0)? Wald={W:.2f}, sd={q}, p={p:.3f}")
    w_loose = np.zeros(k); w_loose[1:5] = 1
    w_tight = np.zeros(k); w_tight[1:5] = 1; w_tight[6:10] = 1
    for lab, w in [("gevsek/gecis rejimi", w_loose), ("siki rejim", w_tight)]:
        est, se = lincomb(b, V, w)
        print(f"Reel faiz katsayilari toplami, {lab}: {est:.3f} (SH {se:.3f}) "
              f"[{est-1.96*se:.3f}, {est+1.96*se:.3f}]")


d = D.dropna()
cols = [c for c in D.columns if c != "y"]
X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols])
bB, VB, r2B, nB = nw_ols(d["y"].values, X)
show("B) piC ~ reel faiz x rejim", names, bB, VB, r2B, nB)
report_regime(bB, VB, X.shape[1])
print("Orneklem:", d.index.min(), "-", d.index.max(), "| siki rejim gozlemi:", int(d["tight"].sum()),
      "| diger:", int((d["tight"] == 0).sum()))
cm = d[[f"r_{a}_{c}" for a, c in GROUPS]].corr().round(2)
print("Reel faiz gecikme gruplari arasi korelasyon:\n", cm)

# ---------------- Model C ----------------
D2 = D.copy()
for l in range(3):
    D2[f"usd_{l}"] = df["dUSD"].shift(l)
d = D2.dropna()
cols2 = [c for c in D2.columns if c != "y"]
X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols2])
bC, VC, r2C, nC = nw_ols(d["y"].values, X)
show("C) B + kur", names + ["kur degisimi t", "kur degisimi t-1", "kur degisimi t-2"], bC, VC, r2C, nC)
report_regime(bC, VC, X.shape[1])
print("Orneklem:", d.index.min(), "-", d.index.max())


# ---------------- Toplam katsayinin belirsizligi (Tablo 5.5) ----------------
def design(fx=False, drop=(), single=False):
    D = pd.DataFrame(index=df.index)
    if single:
        D["r_all"] = sum(r.shift(l) for l in range(13)) / 13
    else:
        for a, c in GROUPS:
            D[f"r_{a}_{c}"] = sum(r.shift(l) for l in range(a, c + 1)) / (c - a + 1)
    rc = [c for c in D.columns]
    t = (df.index >= pd.Period("2023-06", "M")).astype(float)
    D["tight"] = t
    for c in rc:
        D[f"x_{c}"] = D[c] * t
    if fx:
        for l in range(3):
            D[f"usd_{l}"] = df["dUSD"].shift(l)
    D["y"] = df["piC"]
    d = D.dropna().drop(index=[pd.Period(m, "M") for m in drop])
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in d.columns if c != "y"])
    nr = len(rc)
    w_l = np.zeros(X.shape[1]); w_l[1:1 + nr] = 1
    w_t = w_l.copy(); w_t[2 + nr:2 + 2 * nr] = 1
    return d["y"].values, X, w_l, w_t


def sums_nw(y, X, wl, wt, L=3):
    b, V, _, _ = nw_ols(y, X, L)
    return [(w @ b, np.sqrt(w @ V @ w)) for w in (wl, wt)]


def block_boot(y, X, wl, wt, B, reps=2000, seed=1):
    rng = np.random.default_rng(seed)
    n, out = len(y), []
    for _ in range(reps):
        starts = rng.integers(0, n - B + 1, size=int(np.ceil(n / B)))
        ii = np.concatenate([np.arange(s, s + B) for s in starts])[:n]
        if np.linalg.matrix_rank(X[ii]) < X.shape[1]:
            continue
        bb = np.linalg.lstsq(X[ii], y[ii], rcond=None)[0]
        out.append((wl @ bb, wt @ bb))
    out = np.array(out)
    return [np.percentile(out[:, j], [2.5, 97.5]) for j in (0, 1)]


for fx, lab in [(False, "Model B"), (True, "Model C")]:
    print(f"\n=== Toplam katsayinin belirsizligi, {lab} (gevsek/gecis | siki) ===")
    y, X, wl, wt = design(fx)
    b, V, _, _ = nw_ols(y, X)
    se = np.sqrt(np.diag(V))
    print(f"Toplamin SH: kovaryanslarla {np.sqrt(wl @ V @ wl):.3f}, kovaryanslar yok sayilsa {np.sqrt((se[1:5] ** 2).sum()):.3f}")
    print("Gecikme katsayilari arasi korelasyon (gevsek):\n", np.round((V / np.outer(se, se))[1:5, 1:5], 2))
    fmt = lambda e, s: f"{e:.3f} ({s:.3f}) [{e-1.96*s:.3f}, {e+1.96*s:.3f}]"
    for L in (3, 12):
        (el, sl), (et, st) = sums_nw(y, X, wl, wt, L)
        print(f"Newey-West L={L:2d}: {fmt(el, sl)} | {fmt(et, st)}")
    for B in (6, 12):
        ci_l, ci_t = block_boot(y, X, wl, wt, B)
        print(f"Blok bootstrap B={B:2d}: [{ci_l[0]:.3f}, {ci_l[1]:.3f}] | [{ci_t[0]:.3f}, {ci_t[1]:.3f}]")
    for drop, dl in [(("2023-07", "2023-08"), "Tem-Agu 2023 haric"), (("2021-12",), "Ara 2021 haric")]:
        (el, sl), (et, st) = sums_nw(*design(fx, drop))
        print(f"{dl}: {el:.3f} ({sl:.3f}) | {et:.3f} ({st:.3f})")
    (el, sl), (et, st) = sums_nw(*design(fx, single=True))
    print(f"Tek degisken (13 aylik ort. reel faiz): {el:.3f} ({sl:.3f}) | {et:.3f} ({st:.3f})")
print("\nReel faiz 1. derece otokorelasyonu:", round(r.dropna().autocorr(1), 3))
