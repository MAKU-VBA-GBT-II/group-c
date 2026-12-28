"""23 Aralık sunum verisini kullanarak kutu grafiğini yeniden üret."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import mean, quantiles

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "runs/20261223T222119276120Z-578e1de4/sentetik-demo-banka-t0.csv"


def tl(value):
    return f"{value:,.2f}".translate(str.maketrans(".,", ",."))


def main():
    with CSV.open(encoding="utf-8-sig", newline="") as stream:
        rows = sorted((Decimal(r["islem_tutari_try"]), r["islem_id"])
                      for r in csv.DictReader(stream))
    values = [v for v, _ in rows]
    q1, median, q3 = quantiles(values, method="inclusive")
    margin = (q3 - q1) * Decimal("1.5")
    low, high = q1 - margin, q3 + margin
    inside = [v for v in values if low <= v <= high]
    outliers = [(v, key) for v, key in rows if not low <= v <= high]
    print("IQR, alt ve üst sınır:", tl(q3 - q1), tl(low), tl(high))
    for value, key in outliers:
        print(key, tl(value))

    navy, teal, orange = "#15324a", "#087d78", "#ce5814"
    fig, axes = plt.subplots(2, 1, figsize=(12, 6.6))
    fig.subplots_adjust(left=.08, right=.95, top=.78, bottom=.24, hspace=1.15)
    fig.text(.06, .92, "İşlem tutarlarının dağılımı", fontsize=23, weight="bold", color=navy)
    fig.text(.06, .86, f"23 Aralık 2026   /   {len(rows)} işlem   /   TL     •     "
             f"Ortalama {tl(mean(values))} TL     •     {len(outliers)} aykırı işlem", color=teal, fontsize=12)
    for ax, title, xmax in zip(axes, ["Tüm işlemler", "Kutunun ve bıyıkların yakın görünümü"],
                               [float(max(values))*1.04, float(max(inside))*1.08]):
        ax.boxplot([float(v) for v in values], vert=False, whis=1.5, widths=.52,
                   patch_artist=True, boxprops=dict(facecolor="#bde9e2", edgecolor=teal, linewidth=2),
                   medianprops=dict(color=navy, linewidth=3),
                   whiskerprops=dict(color=navy, linewidth=1.6), capprops=dict(color=navy, linewidth=2),
                   flierprops=dict(marker="o", markerfacecolor=orange, markeredgecolor="white", markersize=8))
        ax.set_title(title, loc="left", color=navy, weight="bold")
        ax.set_xlim(-xmax*.01, xmax)
        ax.set_yticks([])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", ".")))
        ax.grid(axis="x", color="#e2ebed")
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=navy)
    for index, (label, value) in enumerate(zip(
            ["Alt bıyık", "Q1", "Medyan", "Q3", "Üst bıyık"],
            [min(inside), q1, median, q3, max(inside)])):
        x = .06 + index*.19
        fig.text(x, .125, label, color=teal, weight="bold")
        fig.text(x, .083, tl(value) + " TL", color=navy, fontsize=12)
    fig.text(.06, .023, "Kutu ortadaki %50’yi, koyu çizgi medyanı, turuncu noktalar aykırı işlemleri gösterir.", color=navy)
    fig.savefig(ROOT / "visuals/kutu-grafigi.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
