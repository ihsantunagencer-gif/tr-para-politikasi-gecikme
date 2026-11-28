# Türkiye'de Para Politikasının Enflasyona Yansıma Gecikmesi (2020–2026)

Bu depo, "Türkiye'de Para Politikasının Enflasyona Yansıma Gecikmesi: Gevşeme ve Sıkılaştırma Dönemlerinin Olay Çalışmasıyla Karşılaştırılması (2020–2026)" başlıklı çalışmanın **replikasyon paketidir**. Paketteki veri ve kodla makaledeki tüm tablo ve şekiller yeniden üretilebilir.

**Araştırma sorusu:** Türkiye'de faiz kararları ile aylık çekirdek enflasyondaki ilk anlamlı değişim arasındaki gecikme, gevşeme ve sıkılaştırma dönemlerinde farklı mıdır?

## Klasör yapısı

```
data/
  raw/
    evds_aylik.csv                  # EVDS'den indirilen aylık seriler (Ocak 2020 – Kasım 2026)
    politika_faizi_kararlari.csv    # TCMB bir hafta vadeli repo faizi, yürürlük tarihleri
  processed/
    analiz_tablosu.csv              # 01_veri_hazirla.py çıktısı
code/
  01_veri_hazirla.py                # verileri birleştirir, aylık enflasyon ve reel faizi hesaplar
  02_olay_calismasi.py              # olay çalışması ve sağlamlık analizleri
  03_sekiller.py                    # Şekil 1 ve Şekil 2 (300 dpi PNG ve PDF)
figures/                            # üretilen şekiller
results/
  saglamlik_tablosu.csv             # makaledeki Tablo 4
```

## Çalıştırma

Python 3.9+ gerekir.

```bash
pip install -r requirements.txt
python code/01_veri_hazirla.py
python code/02_olay_calismasi.py
python code/03_sekiller.py
```

## Değişkenler (`data/raw/evds_aylik.csv`)

| Sütun | Açıklama | EVDS kodu | Not |
| --- | --- | --- | --- |
| `C_nsa` | C çekirdek TÜFE (2025=100) | TP.FE25.OKTG04 | Ham endeks |
| `B_nsa` | B çekirdek TÜFE (2025=100) | TP.FE25.OKTG03 | Ham endeks |
| `CPI_nsa` | Genel TÜFE (2025=100) | TP.TUKFIY2025.GENEL | Ham endeks |
| `CPI_sa` | Genel TÜFE, mevsimsellikten arındırılmış | TP.TUKFIYARND.OKTG01 | |
| `B_sa` | B çekirdek, mevsimsellikten arındırılmış | TP.TUKFIYARND.OKTG03 | |
| `C_sa` | C çekirdek, mevsimsellikten arındırılmış | TP.TUKFIYARND.OKTG04 | **Ana değişken** |
| `AOFM` | TCMB ağırlıklı ortalama fonlama maliyeti (%) | TP.APIFON4 | Günlük serinin aylık aritmetik ortalaması |
| `USDTRY` | ABD doları döviz alış kuru (TL) | TP.DK.USD.A.YTL | Günlük serinin aylık ortalaması |
| `exp12` | 12 ay sonrası yıllık TÜFE beklentisi (%) | TP.PKAUO.S01.E.U | Piyasa Katılımcıları Anketi, uygun ortalama |
| `exp24` | 24 ay sonrası yıllık TÜFE beklentisi (%) | TP.PKAUO.S01.F.U | Piyasa Katılımcıları Anketi, uygun ortalama |

Kasım 2026 satırında fiyat endeksleri boştur; veriler indirildiğinde Kasım TÜFE'si henüz yayımlanmamıştı.

Politika faizi (`politika_faizi_kararlari.csv`), TCMB'nin "1 Hafta Repo" faiz tablosundan alınmıştır: <https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Temel+Faaliyetler/Para+Politikasi/Merkez+Bankasi+Faiz+Oranlari/1+Hafta+Repo>

## Yöntem özeti

- **Aylık enflasyon:** π(t) = 100 × ln[P(t) / P(t−1)]
- **Beklenen reel faiz:** r(t) = 100 × {[1 + i(t)/100] / [1 + πᵉ(t)/100] − 1}
- **Olaylar:** S0 (Eyl 2020), L1 (Eyl 2021), L2 (Ağu 2022), S1 (Haz 2023), E1 (Ara 2024)
- **Anlamlı sapma kuralı:** Olay öncesi 6 ayın ortalamasından sapma, beklenen yönde art arda iki ay max(0,5 puan; baz dönem standart sapması) eşiğini aşarsa anlamlı sayılır.
- **Sağlamlık:** 8 alternatif tanım ve reel faizin işaret değiştirdiği aya göre alternatif olay tarihi.

## Veri kaynağı ve atıf

Veriler Türkiye Cumhuriyet Merkez Bankası Elektronik Veri Dağıtım Sistemi'nden (EVDS, <https://evds3.tcmb.gov.tr>) 28 Kasım 2026'da indirilmiştir. Fiyat endekslerinin asıl kaynağı TÜİK'tir. Verileri kullanırken TCMB EVDS'yi kaynak olarak gösteriniz ve EVDS kullanım şartlarına uyunuz. Mevsimsellikten arındırılmış seriler zamanla revize edilebilir; güncel indirmelerde küçük farklar çıkabilir.

## Yapay zekâ kullanım beyanı

Bu çalışmada yapay zekâ asistanı Claude (Anthropic) ve Gemini kullanılmıştır. Claude; verilerin EVDS ve TCMB kaynaklarından derlenmesinde, analiz kodunun (Python) yazılmasında, olay çalışması yönteminin tasarlanmasında, şekillerin üretilmesinde ve literatür taramasında destek vermiştir. Tüm veriler, sonuçlar ve kaynaklar yazar tarafından kontrol edilmiştir. Çalışmanın içeriğine ilişkin sorumluluk yazara aittir.

## Yazar

İhsan Tuna Gençer Bahçeşehir Üniversitesi Ekonomi
