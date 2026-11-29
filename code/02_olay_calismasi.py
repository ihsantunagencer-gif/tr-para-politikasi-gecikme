"""Olay calismasi: her olay icin 'ilk belirgin ay'i bulur ve saglamlik tablosunu uretir."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "analiz_tablosu.csv")
df["month"] = pd.PeriodIndex(df["month"], freq="M")
df = df.set_index("month")

# (kod, aciklama, olay ayi, beklenen yon: +1 yukselis, -1 dusus)
EVENTS = [("S0", "Sikilastirma", "2020-09", -1), ("L1", "Gevseme", "2021-09", +1),
          ("L2", "Gevseme", "2022-08", +1), ("S1", "Sikilastirma", "2023-06", -1),
          ("E1", "Gevseme (siki rejimde)", "2024-12", +1)]


def first_significant(dev, thr, sign, consec, horizon):
    """Sapmanin beklenen yonde art arda `consec` ay esigi astigi ilk k."""
    for k in range(0, horizon + 1):
        if all(pd.notna(dev.get(j)) and sign * dev[j] >= thr for j in range(k, k + consec)):
            return k
    return None


def study(var="piC", base_len=6, rule="max", consec=2, horizon=9, events=EVENTS, verbose=False):
    out = {}
    for code, name, month, sign in events:
        t0 = pd.Period(month, freq="M")
        base = df[var].loc[t0 - base_len: t0 - 1]
        mu, sd = base.mean(), base.std(ddof=1)
        thr = {"fixed": 0.5, "sd": sd, "max": max(0.5, sd)}[rule]
        dev = pd.Series({k: df[var].get(t0 + k, np.nan) - mu for k in range(0, horizon + consec)})
        out[code] = first_significant(dev, thr, sign, consec, horizon)
        if verbose:
            print(f"\n{code} {name} t0={month} baz ort={mu:.2f} ss={sd:.2f} esik={thr:.2f} ilk belirgin k={out[code]}")
            print("  sapmalar:", " ".join(f"{dev[k]:.2f}" for k in range(0, horizon + 1)))
    return out


print("=== Ana tanim, 18 aylik pencere ===")
study(horizon=18, verbose=True)

SPECS = [("Ana kural", "piC", 6, "max", 2), ("Sabit 0,5 puan esik", "piC", 6, "fixed", 2),
         ("Yalnizca 1 SS esik", "piC", 6, "sd", 2), ("Tek ay yeterli", "piC", 6, "max", 1),
         ("3 aylik baz donem", "piC", 3, "max", 2), ("3 aylik hareketli ortalama", "piC_ma3", 6, "max", 2),
         ("Kurla iliskili kismi cikarilmis", "piC_fxadj", 6, "max", 2), ("B cekirdek", "piB", 6, "max", 2)]
rows = []
for label, var, bl, rule, c in SPECS:
    r = study(var, bl, rule, c, horizon=18)
    rows.append([label] + [("yok" if r[e[0]] is None else r[e[0]]) for e in EVENTS])
rob = pd.DataFrame(rows, columns=["Tanim"] + [e[0] for e in EVENTS])
print("\n=== Saglamlik tablosu (ilk belirgin ay k; 'yok' = 18 ayda yok) ===")
print(rob.to_string(index=False))
(ROOT / "results").mkdir(exist_ok=True)
rob.to_csv(ROOT / "results" / "saglamlik_tablosu.csv", index=False)

# Alternatif olay tarihi: beklenen reel faizin isaret degistirdigi ay
ALT = [("L1*", "Reel faiz negatife dondu", "2021-11", +1), ("S1*", "Reel faiz pozitife dondu", "2023-12", -1)]
print("\n=== Alternatif olay tarihi ===")
for label, var, rule in [("Ana kural", "piC", "max"), ("Sabit esik", "piC", "fixed"),
                         ("Kurla iliskili kismi cikarilmis, ana", "piC_fxadj", "max"), ("Kurla iliskili kismi cikarilmis, sabit", "piC_fxadj", "fixed")]:
    print(label, study(var, 6, rule, 2, horizon=18, events=ALT))
