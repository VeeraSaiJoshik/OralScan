"""Plot image classes and patient risk factors for the Peradeniya dataset.

Uses the aggregate counts in results/dataset_summary.csv. With --from-raw it
rebuilds that file from the dataset's own CSVs (not distributed here).
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "AI_Training" / "datasets" / "Raw Data"
SUMMARY = ROOT / "results" / "dataset_summary.csv"
OUT = Path(__file__).resolve().parent / "output"
BLUE, INK, MUTED = "#257de0", "#191919", "#666666"
CLASSES = {"OPMD": "OPMD", "Benign": "Benign", "Healthy": "Healthy", "OCA": "Oral cancer (OCA)"}
FACTORS = {"Chewing_Betel_Quid": "Betel quid chewing", "Smoking": "Smoking", "Alcohol": "Alcohol"}


def rebuild():
    def read(name):
        with open(RAW / name, encoding="utf-8-sig") as f:
            return [{k.strip(): v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
    images, patients = read("Imagewise_Data.csv"), read("Patientwise_Data.csv")
    counts = Counter(r["Category"] for r in images)
    rows = [("image_class", CLASSES[k], counts[k], len(images)) for k in CLASSES]
    rows += [("patient_risk_factor", label, sum(p[k] == "Yes" for p in patients), len(patients))
             for k, label in FACTORS.items()]
    with open(SUMMARY, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "label", "count", "total"])
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-raw", action="store_true")
    if ap.parse_args().from_raw:
        rebuild()
    with open(SUMMARY) as f:
        rows = list(csv.DictReader(f))
    OUT.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4))
    panels = [("image_class", "Images by class", "images"),
              ("patient_risk_factor", "Risk factors", "patients")]
    for ax, (group, title, unit) in zip(axes, panels):
        data = sorted((r for r in rows if r["group"] == group), key=lambda r: int(r["count"]))
        total = int(data[0]["total"])
        pct = [100 * int(r["count"]) / total for r in data]
        ax.barh([r["label"] for r in data], pct, height=0.55, color=BLUE)
        for i, (p, r) in enumerate(zip(pct, data)):
            ax.text(p + max(pct) * 0.02, i, f"{p:.1f}%  ({int(r['count']):,})",
                    va="center", color=INK, fontsize=10)
        ax.set_title(f"{title} (n = {total:,} {unit})", loc="left", color=INK, fontsize=12)
        ax.set_xlim(0, max(pct) * 1.35)
        ax.set_xticks([])
        ax.tick_params(colors=INK, length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.tight_layout(w_pad=3)
    fig.savefig(OUT / "dataset_distribution.png", dpi=160)


if __name__ == "__main__":
    main()
