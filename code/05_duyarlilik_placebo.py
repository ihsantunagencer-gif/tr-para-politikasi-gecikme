"""Bolum 5.3 ek analizleri: kriter birlesimleri (192 tanim), placebo testi ve kur gecikme uzunlugu.

Calistirma: python 05_duyarlilik_placebo.py  (once 01_veri_hazirla.py calismis olmali)
"""
import contextlib
import io
import itertools
from pathlib import Path
import runpy

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(HERE / "02_olay_calismasi.py"))
df, first_significant = g["df"], g["first_significant"]


def k_of(t0, sign, var="piC", base_len=6, thr_fixed=0.5, use_sd=True, consec=2, horizon=18):
    t0 = pd.Period(t0, freq="M")
    base = df[var].loc[t0 - base_len: t0 - 1]
    mu, sd = base.mean(), base.std(ddof=1)
    thr = max(thr_fixed, sd) if use_sd else thr_fixed
    dev = pd.Series({k: df[var].get(t0 + k, np.nan) - mu for k in range(0, horizon + consec)})
    return first_significant(dev, thr, sign, consec, horizon)


# ---------- 1) Tum kriter birlesimleri ----------
rows = []
for var, bl, thr, use_sd, c in itertools.product(["piC", "piB"], [3, 6, 9, 12], [0.25, 0.5, 0.75, 1.0],
                                                 [False, True], [1, 2, 3]):
    rows.append(dict(gosterge=var, baz=bl, esik=thr, ss_ile=use_sd, ardisik=c,
                     L1=k_of("2021-09", +1, var, bl, thr, use_sd, c),
                     S1=k_of("2023-06", -1, var, bl, thr, use_sd, c)))
r = pd.DataFrame(rows)
L1 = r["L1"].fillna(99)
S1 = r["S1"].fillna(99)
print("=== Kriter birlesimleri ===")
print("Toplam tanim:", len(r))
print("L1 ilk belirgin ay dagilimi:", r["L1"].value_counts(dropna=False).sort_index().to_dict())
print("S1 ilk belirgin ay dagilimi (NaN = 18 ayda yok):", r["S1"].value_counts(dropna=False).sort_index().to_dict())
print("S1 9 ay icinde gorulen tanim sayisi:", int((S1 <= 9).sum()))
print("Gevseme sikilastirmadan hizli olan tanim sayisi:", int((L1 < S1).sum()))
(HERE.parent / "results").mkdir(exist_ok=True)
r.to_csv(HERE.parent / "results" / "kriter_birlesimleri.csv", index=False)

# ---------- 2) Placebo testi ----------
months = [m for m in df.index if m >= pd.Period("2020-08", "M") and m + 10 <= pd.Period("2026-10", "M")]


def rates(ms):
    up = [k_of(m, +1, horizon=9) for m in ms]
    dn = [k_of(m, -1, horizon=9) for m in ms]
    n = len(ms)
    return (n, sum(k is not None and k <= 2 for k in up) / n, sum(k is not None for k in up) / n,
            sum(k is not None for k in dn) / n)


print("\n=== Placebo testi (ana kural, her ay sahte olay ayi) ===")
n, u2, u9, d9 = rates(months)
print(f"{n} ay ({months[0]}-{months[-1]}): yukselis 2 ayda {u2:.0%}, yukselis 9 ayda {u9:.0%}, dusus 9 ayda {d9:.0%}")
shock = lambda m: (pd.Period("2021-04", "M") <= m <= pd.Period("2022-02", "M")) or \
                  (pd.Period("2022-12", "M") <= m <= pd.Period("2023-08", "M"))
calm = [m for m in months if not shock(m)]
n, u2, u9, d9 = rates(calm)
print(f"Buyuk sok pencereleri haric {n} ay: yukselis 2 ayda {u2:.0%}, yukselis 9 ayda {u9:.0%}, dusus 9 ayda {d9:.0%}")

# ---------- 3) Kur gecikme uzunlugu ----------
print("\n=== Kur gecis katsayilari, farkli gecikme uzunluklari ===")
for L in [0, 1, 2, 3, 5, 6]:
    X = pd.concat([df["dUSD"].shift(l) for l in range(L + 1)], axis=1)
    ok = X.notna().all(axis=1) & df["piC"].notna()
    A = np.column_stack([np.ones(ok.sum()), X[ok].values])
    y = df.loc[ok, "piC"].values
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    e = y - A @ b
    r2 = 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
    print(f"0-{L} ay: katsayilar {np.round(b[1:], 3)}, toplam {b[1:].sum():.3f}, R2 {r2:.2f}, N {ok.sum()}")
