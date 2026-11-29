"""Ham EVDS verisini ve politika faizi kararlarini birlestirip analiz tablosunu olusturur."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "evds_aylik.csv")
df["month"] = pd.PeriodIndex(df["month"], freq="M")
df = df.set_index("month")

# Politika faizi: yururluk tarihlerinden gunluk seri, sonra ay sonu ve ay ortalamasi
pr = pd.read_csv(RAW / "politika_faizi_kararlari.csv")
pr["d"] = pd.to_datetime(pr["effective_date"], format="%d.%m.%Y")
days = pd.date_range(pr["d"].min(), "2026-11-30", freq="D")
daily = pd.Series(np.nan, index=days)
for _, r in pr.iterrows():
    daily[r["d"]] = r["rate"]
daily = daily.ffill()
df["policy_end"] = daily.groupby(daily.index.to_period("M")).last()
df["policy_avg"] = daily.groupby(daily.index.to_period("M")).mean().round(2)

# Aylik degisimler: log fark x 100
logdiff = lambda c: 100 * np.log(df[c] / df[c].shift(1))
df["piC"] = logdiff("C_sa")      # C cekirdek, mevsimsellikten arindirilmis (ana degisken)
df["piB"] = logdiff("B_sa")
df["piCPI"] = logdiff("CPI_sa")
df["dUSD"] = logdiff("USDTRY")
df["piC_ma3"] = df["piC"].rolling(3).mean()
df["annual_CPI"] = 100 * (df["CPI_nsa"] / df["CPI_nsa"].shift(12) - 1)

# Beklenen (ex-ante) reel faiz, Fisher iliskisinin tam bicimi
df["real_exante_policy"] = 100 * ((1 + df["policy_end"] / 100) / (1 + df["exp12"] / 100) - 1)
df["real_exante_aofm"] = 100 * ((1 + df["AOFM"] / 100) / (1 + df["exp12"] / 100) - 1)

# Kurla iliskili kismin ayrilmasi: piC'yi kurun bu ay ve onceki 2 aydaki degisimine regrese et
X = pd.concat([df["dUSD"], df["dUSD"].shift(1), df["dUSD"].shift(2)], axis=1)
ok = X.notna().all(axis=1) & df["piC"].notna()
A = np.column_stack([np.ones(ok.sum()), X[ok].values])
b, *_ = np.linalg.lstsq(A, df.loc[ok, "piC"].values, rcond=None)
print("Kur gecis katsayilari (sabit, t, t-1, t-2):", b.round(3), "toplam:", b[1:].sum().round(3))
df["piC_fxadj"] = np.nan
df.loc[ok, "piC_fxadj"] = df.loc[ok, "piC"] - X[ok].values @ b[1:]

df.to_csv(OUT / "analiz_tablosu.csv", float_format="%.3f")
print("Yazildi:", OUT / "analiz_tablosu.csv")
