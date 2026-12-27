
import csv
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
SONUC = ROOT / "sonuc"
SEKIL = ROOT / "sekil"

SEKIL.mkdir(exist_ok=True)


def oku(dosya):
    with open(SONUC / dosya, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kaydet(dosya):
    plt.tight_layout()
    plt.savefig(SEKIL / dosya, dpi=200)
    plt.close()
    print(f"Olusturuldu: {dosya}")


# Z2 - Chunk boyutu karsilastirmasi
veri = oku("laptop_z2.csv")

seri = next(float(r["sure_s"]) for r in veri
            if r["yontem"] == "seri")

satirlar = [r for r in veri
            if r["yontem"].startswith("ic_dynamic_")]

satirlar.sort(key=lambda r: int(r["yontem"].split("_")[-1]))

chunk = [r["yontem"].split("_")[-1] for r in satirlar]
sure = [float(r["sure_s"]) for r in satirlar]

plt.figure(figsize=(8, 5))
plt.plot(chunk, sure, marker="o", label="Paralel p=2")
plt.axhline(seri, linestyle="--", label="Seri p=1")
plt.xlabel("Chunk boyutu")
plt.ylabel("Sure (s)")
plt.title("Z2 - Chunk boyutu (G3, yerel VM)")
plt.grid(alpha=0.3)
plt.legend()
kaydet("z2_chunk.png")


# Spektrum duzeltme
veri = oku("laptop_z2_spektrum.csv")

oncesi = max(
    (r for r in veri if r["yontem"] == "ic_spektrum_oncesi"),
    key=lambda r: r["zaman"]
)

sonrasi = max(
    (r for r in veri if r["yontem"] == "ic_spektrum"),
    key=lambda r: r["zaman"]
)

sure = [float(oncesi["sure_s"]),
        float(sonrasi["sure_s"])]

plt.figure(figsize=(7, 5))
cubuk = plt.bar(["Oncesi", "Sonrasi"], sure)
plt.bar_label(cubuk, fmt="%.4f", padding=3)
plt.ylim(0, max(sure) * 1.15)
plt.ylabel("Sure (s)")
plt.title("Spektrum duzeltme (G3, p=2, yerel VM)")
kaydet("z2_spektrum.png")


# I1 - SIMD karsilastirmasi
veri = oku("laptop_i1.csv")

girdiler = ["G1-ffi.lcb", "G2-karisik.lcb", "G3-uzun.lcb"]

yontemler = [
    "i1_simd_kapali",
    "i1_simd_faz",
    "i1_simd_tam"
]

etiketler = ["SIMD 0", "SIMD 1", "SIMD 2"]

plt.figure(figsize=(9, 5))

for i, yontem in enumerate(yontemler):
    sure = [
        next(float(r["sure_s"]) for r in veri
             if r["yontem"] == yontem
             and r["girdi"] == girdi
             and r["p"] == "2")
        for girdi in girdiler
    ]

    konum = [x + (i - 1) * 0.25 for x in range(3)]
    cubuk = plt.bar(konum, sure, width=0.25,
                    label=etiketler[i])
    plt.bar_label(cubuk, fmt="%.2f", padding=2, fontsize=8)

plt.xticks(range(3), ["G1-ffi", "G2-karisik", "G3-uzun"])
plt.ylabel("Sure (s)")
plt.title("I1 - SIMD karsilastirmasi (p=2, yerel VM)")
plt.legend()
plt.grid(axis="y", alpha=0.3)
kaydet("i1_simd.png")
