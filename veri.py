"""World Happiness Report 2024 CSV dosyasını okur ve temizler."""
import pandas as pd

# Orijinal sütun adı -> projede kullanılan Türkçe ad
SUTUNLAR = {
    "Country name": "ulke",
    "Regional indicator": "bolge",
    "Ladder score": "puan",
    "upperwhisker": "puan_ust",
    "lowerwhisker": "puan_alt",
    "Log GDP per capita": "gelir",
    "Social support": "sosyal_destek",
    "Healthy life expectancy": "saglikli_yasam",
    "Freedom to make life choices": "ozgurluk",
    "Generosity": "comertlik",
    "Perceptions of corruption": "yolsuzluk",
    "Dystopia + residual": "distopya_artik",
}

BOLGELER = {
    "Western Europe": "Batı Avrupa",
    "Central and Eastern Europe": "Orta ve Doğu Avrupa",
    "North America and ANZ": "Kuzey Amerika ve Okyanusya",
    "Latin America and Caribbean": "Latin Amerika ve Karayipler",
    "Middle East and North Africa": "Orta Doğu ve Kuzey Afrika",
    "Commonwealth of Independent States": "Bağımsız Devletler Topluluğu",
    "East Asia": "Doğu Asya",
    "Southeast Asia": "Güneydoğu Asya",
    "South Asia": "Güney Asya",
    "Sub-Saharan Africa": "Sahra Altı Afrika",
}


def veri_oku(dosya):
    """CSV'yi okur ve beklenen sütunların var olduğunu kontrol eder."""
    ham = pd.read_csv(dosya)
    eksik = [s for s in SUTUNLAR if s not in ham.columns]
    if eksik:
        raise ValueError(f"Yanlış dosya olabilir, şu sütunlar bulunamadı: {eksik}")
    return ham


def temizle(ham):
    """Ham tabloyu analize hazırlar: sütun adları, bölge çevirisi, yeni sütunlar."""
    df = ham[list(SUTUNLAR)].rename(columns=SUTUNLAR)
    df = df.dropna(subset=["ulke", "puan"]).drop_duplicates(subset="ulke")
    # Etken değerleri eksik ülkeler silinmez: puanları var, sıralamada yer almalılar.

    df["ulke"] = df["ulke"].str.strip().replace({"Turkiye": "Türkiye"})
    df["bolge"] = df["bolge"].replace(BOLGELER)
    df["sira"] = df["puan"].rank(ascending=False, method="min").astype(int)
    df["sinif"] = pd.cut(
        df["puan"],
        bins=[0, 4, 5, 6, 7, 10],
        labels=["< 4.0", "4.0-4.9", "5.0-5.9", "6.0-6.9", "7.0+"],
        right=False,
    )
    return df.sort_values("sira").reset_index(drop=True)
