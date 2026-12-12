"""Plot the U-Net training logs in results/training_logs.

Run from anywhere: python graphs/plot_training_logs.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "results" / "training_logs"
OUT = Path(__file__).resolve().parent / "output"

RUNS = [
    ("resnet34_unfrozen.csv", "ResNet34 U-Net, encoder trainable"),
    ("resnet34_frozen_encoder.csv", "ResNet34 U-Net, encoder frozen"),
]
TRAIN, VAL = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def main():
    OUT.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, (name, title) in zip(axes, RUNS):
        with open(LOGS / name) as f:
            rows = list(csv.DictReader(f))
        epochs = [int(r["epoch"]) for r in rows]
        for key, label, color in (("train_f1", "Training", TRAIN), ("val_f1", "Validation", VAL)):
            ys = [float(r[key]) for r in rows]
            ax.plot(epochs, ys, color=color, lw=2, label=label)
            ax.annotate(f"{ys[-1]:.2f}", (epochs[-1], ys[-1]), xytext=(6, 0),
                        textcoords="offset points", va="center", color=INK, fontsize=10)
        best = max(rows, key=lambda r: float(r["val_f1"]))
        x, y = int(best["epoch"]), float(best["val_f1"])
        ax.plot(x, y, "o", ms=8, color=VAL, mec="white", mew=2)
        ax.annotate(f"best validation {y:.2f} (epoch {x})", (x, y), xytext=(10, -34),
                    textcoords="offset points", color=INK, fontsize=10)
        ax.set_title(title, loc="left", color=INK, fontsize=12)
        ax.set_xlabel("Epoch", color=MUTED)
        ax.set_xlim(0, 54)
        ax.set_ylim(0, 1)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(colors=MUTED, length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
    axes[0].set_ylabel("F1 score (threshold 0.5)", color=MUTED)
    axes[0].legend(frameon=False, loc="upper left", labelcolor=INK)
    fig.suptitle("Lesion segmentation, exploratory runs: validation F1 peaks within 4 epochs",
                 x=0.01, ha="left", color=INK, fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "unet_training_f1.png", dpi=160)


if __name__ == "__main__":
    main()
