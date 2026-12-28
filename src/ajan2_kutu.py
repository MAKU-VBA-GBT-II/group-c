"""#92 · SAML-D örneklemi, her döviz kendi biriminde. Python + Matplotlib."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.cbook import boxplot_stats
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]


def sayi(x):
    return f"{x:,.2f}".translate(str.maketrans(".,", ",."))


def main():
    with (ROOT / "data/saml-d-500.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    fig, axes = plt.subplots(2, 1, figsize=(11, 6))
    fig.subplots_adjust(left=.09, right=.95, top=.81, bottom=.22, hspace=.92)
    fig.suptitle("SAML-D   /   İşlem tutarlarının dağılımı", fontsize=19, x=.06, ha="left")
    fig.text(.06, .89, "500 işlem   •   Her para biriminde 250 gözlem   •   Kaynak  data/saml-d-500.csv")
    out = ROOT / "visuals"
    out.mkdir(exist_ok=True)
    with (out / "ajan2-aykiri.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["islem_id", "doviz_cinsi", "doviz_tutari"])
        for ax, code, color in zip(axes, ["USD", "EUR"], ["#14699a", "#097667"]):
            group = [r for r in rows if r["doviz_cinsi"] == code]
            values = [float(r["doviz_tutari"]) for r in group]
            st = boxplot_stats(values, whis=1.5)[0]
            for r, v in zip(group, values):
                if v < st["whislo"] or v > st["whishi"]:
                    writer.writerow(["SAML-" + r["kaynak_sira"], code, r["doviz_tutari"]])
            ax.bxp([st], vert=False, widths=.55, patch_artist=True,
                   boxprops={"facecolor": color}, medianprops={"color": "#ffcf57", "lw": 3},
                   flierprops={"marker": "o", "markeredgecolor": "#a93d26", "alpha": .7})
            ax.set_yticks([])
            ax.set_ylabel(code, rotation=0, labelpad=22, weight="bold")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: sayi(x)[:-3]))
            ax.grid(axis="x", alpha=.2)
            ax.set_axisbelow(True)
            labels = [sayi(st[k]) for k in ("whislo", "q1", "med", "q3", "whishi", "mean")]
            print(code, labels, len(st["fliers"]), max(values))
            ax.set_title("Alt uç {}    Q1 {}    Medyan {}    Q3 {}    Üst uç {}    Ortalama {}".format(*labels),
                         loc="left", fontsize=10)
    fig.text(.06, .085, "Kutu ortadaki %50’yi, sarı çizgi medyanı gösterir. Bıyıklar Q1 − 1,5 × IQR ve Q3 + 1,5 × IQR sınırları içindeki")
    fig.text(.06, .045, "en uç gözlemlere uzanır. IQR = Q3 − Q1. Kırmızı noktalar sınır dışındaki tutarlardır. Her eksen kendi para birimindedir.")
    fig.savefig(out / "ajan2-kutu.png", dpi=135)
    plt.close(fig)


if __name__ == "__main__":
    main()
