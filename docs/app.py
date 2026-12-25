from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import grafikler

st.set_page_config(page_title="Dünya Mutluluk Analizi", layout="wide")

# Colab'da CSV, app.py'nin yanındadır; tarayıcıda (stlite) dosyalar çalışma klasörüne bağlanır
KLASOR = Path(__file__).parent if "__file__" in globals() else Path(".")
CSV = KLASOR / "mutluluk.csv"


@st.cache_data
def veri_yukle():
    """CSV'yi bir kez okur; sonuç önbellekte (cache) tutulur."""
    return pd.read_csv(CSV)


def goster(fig):
    st.pyplot(fig)
    plt.close(fig)          # belleği boşalt; yoksa her etkileşimde grafikler birikir


tum = veri_yukle()

st.title("Dünya Mutluluk Raporu 2024 Analizi")
st.caption(f"Veri: World Happiness Report 2024 (Kaggle) · {len(tum)} ülke")

# ---- Kenar çubuğu: kullanıcının değiştirebildiği filtreler ----
st.sidebar.header("Filtreler")
bolge = st.sidebar.selectbox("Bölge", ["Tümü"] + sorted(tum["bolge"].unique()))
min_puan = st.sidebar.slider("Minimum mutluluk puanı", 1.0, 7.5, 1.0, step=0.1)

# Etken verisi eksik ülkeler karşılaştırılamaz, bu yüzden listeye alınmaz
ulkeler = sorted(tum.dropna(subset=list(grafikler.ETKENLER))["ulke"])
ulke = st.sidebar.selectbox("Karşılaştırılacak ülke", ulkeler, index=ulkeler.index("Türkiye"))

df = tum[tum["puan"] >= min_puan]
if bolge != "Tümü":
    df = df[df["bolge"] == bolge]
if df.empty:
    st.warning("Bu filtrelerle eşleşen ülke yok. Filtreleri gevşetin.")
    st.stop()

# ---- Özet kartları ----
m = grafikler.ozet_metrikler(df)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Ülke sayısı", m["ulke_sayisi"])
k2.metric("Ortalama puan", f"{m['ort_puan']:.2f}")
k3.metric("En yüksek puan", f"{m['en_mutlu_puan']:.2f}")
k4.metric("En düşük puan", f"{m['en_mutsuz_puan']:.2f}")
st.caption(f"En mutlu: {m['en_mutlu']} · En mutsuz: {m['en_mutsuz']}")

# ---- Sekmeler ----
sek1, sek2, sek3, sek4 = st.tabs(["Sıralama", "Dağılım ve etkenler", "Ülke karşılaştırma", "Tablo"])

with sek1:
    goster(grafikler.grafik_siralama(df))
    goster(grafikler.grafik_bolgeler(df))

with sek2:
    sol, sag = st.columns(2)
    with sol:
        goster(grafikler.grafik_dagilim(df))
    with sag:
        goster(grafikler.grafik_gelir(df, ulke))
    goster(grafikler.grafik_korelasyon(tum))
    st.caption("Korelasyon grafiği filtrelerden etkilenmez; her zaman tüm ülkelerle hesaplanır.")

with sek3:
    satir = tum[tum["ulke"] == ulke].iloc[0]
    st.subheader(f"{ulke}: {satir['puan']:.2f} puan, {len(tum)} ülke içinde {satir['sira']}. sırada")
    goster(grafikler.grafik_ulke(tum, ulke))

with sek4:
    st.dataframe(df[["sira", "ulke", "bolge", "puan", *grafikler.ETKENLER]], hide_index=True)

st.divider()
st.caption(
    "Eğitim amaçlı bir uygulamadır. Etken sütunları ham ölçüm değil, etkenin puana katkısıdır. "
    "Korelasyon, neden-sonuç ilişkisi kanıtlamaz."
)
