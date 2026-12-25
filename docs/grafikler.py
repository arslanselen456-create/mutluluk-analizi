"""Rapor grafikleri: her fonksiyon bir Matplotlib Figure döndürür."""
import matplotlib.pyplot as plt
import numpy as np

LACIVERT, SARI, ACIK_MAVI = "#1B4181", "#FFB800", "#8FADE0"

ETKENLER = {
    "gelir": "Kişi başına gelir",
    "sosyal_destek": "Sosyal destek",
    "saglikli_yasam": "Sağlıklı yaşam süresi",
    "ozgurluk": "Seçim özgürlüğü",
    "comertlik": "Cömertlik",
    "yolsuzluk": "Düşük yolsuzluk algısı",
}


def ozet_metrikler(df):
    """Rapor ve uygulama kartlarında gösterilen özet sayılar."""
    en_mutlu = df.loc[df["puan"].idxmax()]
    en_mutsuz = df.loc[df["puan"].idxmin()]
    return {
        "ulke_sayisi": len(df),
        "ort_puan": df["puan"].mean(),
        "en_mutlu": en_mutlu["ulke"],
        "en_mutlu_puan": en_mutlu["puan"],
        "en_mutsuz": en_mutsuz["ulke"],
        "en_mutsuz_puan": en_mutsuz["puan"],
    }


def grafik_bolgeler(df):
    """Bölgelere göre ortalama mutluluk puanı."""
    ort = df.groupby("bolge")["puan"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(ort.index, ort.values, color=LACIVERT)
    for y, x in enumerate(ort.values):
        ax.text(x + 0.05, y, f"{x:.2f}", va="center", fontsize=9)
    ax.set_xlim(0, 8)
    ax.set_title("Bölgelere Göre Ortalama Mutluluk Puanı")
    ax.set_xlabel("Ortalama puan (0-10)")
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def grafik_dagilim(df):
    """Mutluluk puanlarının dağılımı ve ortalaması."""
    ort = df["puan"].mean()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(df["puan"], bins=np.arange(1.5, 8.01, 0.5), color=LACIVERT, edgecolor="white")
    ax.axvline(ort, color=SARI, linewidth=2.5, label=f"Ortalama: {ort:.2f}")
    ax.set_title("Mutluluk Puanı Dağılımı")
    ax.set_xlabel("Mutluluk puanı")
    ax.set_ylabel("Ülke sayısı")
    ax.legend(loc="upper left")
    fig.tight_layout()
    return fig


def grafik_gelir(df, odak="Türkiye"):
    """Gelir katkısı - mutluluk ilişkisi; odak ülke sarı ile vurgulanır."""
    d = df.dropna(subset=["gelir"])
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(d["gelir"], d["puan"], s=28, alpha=0.6, color=LACIVERT, edgecolor="none")
    if len(d) >= 10:                                 # az noktayla eğilim çizgisi yanıltır
        egim, sabit = np.polyfit(d["gelir"], d["puan"], 1)
        x = np.array([d["gelir"].min(), d["gelir"].max()])
        ax.plot(x, egim * x + sabit, color=ACIK_MAVI, linewidth=2, label="Doğrusal eğilim")
        ax.legend(loc="upper left")
    for _, satir in d[d["ulke"] == odak].iterrows():
        ax.scatter(satir["gelir"], satir["puan"], s=90, color=SARI, edgecolor="black", zorder=3)
        ax.annotate(odak, (satir["gelir"], satir["puan"]), xytext=(0, -16),
                    textcoords="offset points", ha="center", fontweight="bold")
    ax.set_title("Gelir ve Mutluluk")
    ax.set_xlabel("Gelirin puana katkısı")
    ax.set_ylabel("Mutluluk puanı")
    ax.grid(alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def grafik_korelasyon(df):
    """Her etkenin mutluluk puanıyla Pearson korelasyonu."""
    kor = df[list(ETKENLER)].corrwith(df["puan"]).rename(ETKENLER).sort_values()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(kor.index, kor.values, color=LACIVERT)
    for y, x in enumerate(kor.values):
        ax.text(max(x, 0) + 0.01, y, f"{x:.2f}", va="center", fontsize=9)
    ax.set_xlim(min(0, kor.min() - 0.05), 1)
    ax.set_title("Etkenlerin Mutluluk Puanıyla Korelasyonu")
    ax.set_xlabel("Korelasyon katsayısı (r)")
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def grafik_siralama(df, n=10):
    """En mutlu ve en mutsuz n ülke; seçimde az ülke varsa hepsi tek grupta gösterilir."""
    d = df.sort_values("puan")
    if len(d) > 2 * n:
        gruplar = [(d.tail(n), f"En Mutlu {n} Ülke", LACIVERT),
                   (d.head(n), f"En Mutsuz {n} Ülke", ACIK_MAVI)]
    else:
        gruplar = [(d, "Seçilen Ülkelerin Sıralaması", LACIVERT)]
    yukseklik = max(2.2, 0.32 * len(gruplar[0][0]) + 1)
    fig, eksenler = plt.subplots(1, len(gruplar), figsize=(9, yukseklik), squeeze=False)
    for ax, (g, baslik, renk) in zip(eksenler[0], gruplar):
        ax.barh(g["ulke"], g["puan"], color=renk)
        for y, x in enumerate(g["puan"]):
            ax.text(x + 0.1, y, f"{x:.2f}", va="center", fontsize=9)
        ax.set_xlim(0, 9)
        ax.set_title(baslik)
        ax.set_xlabel("Mutluluk puanı")
        ax.grid(axis="x", alpha=0.3)
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def grafik_ulke(df, ulke="Türkiye"):
    """Bir ülkenin etken katkılarını tüm ülkelerin ortalamasıyla karşılaştırır."""
    satir = df[df["ulke"] == ulke].iloc[0]
    konum = np.arange(len(ETKENLER))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for kayma, degerler, renk, etiket in (
        (-0.2, [satir[k] for k in ETKENLER], SARI, ulke),
        (0.2, [df[k].mean() for k in ETKENLER], LACIVERT, "Dünya ortalaması"),
    ):
        ax.barh(konum + kayma, degerler, height=0.37, color=renk, label=etiket)
        for y, x in zip(konum + kayma, degerler):
            ax.text(x + 0.02, y, f"{x:.2f}", va="center", fontsize=8)
    ax.set_yticks(konum, ETKENLER.values())
    ax.invert_yaxis()
    ax.set_xlim(0, 2.4)
    ax.set_title(f"{ulke} ve Dünya Ortalaması: Etkenlerin Puana Katkısı")
    ax.set_xlabel("Puana katkı")
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig
