"""Render README figures from recorded grouped ML evaluation and XSim outputs."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
evaluation = json.loads((ROOT / "sim/rgb_calibration_20261128/evaluation/evaluation.json").read_text())
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "#f8fafc", "axes.facecolor": "#f8fafc"})

fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
for ax, scope, field, title, denominator in zip(
        axes, ["readable", "reviewed_groups", None],
        ["symbol_errors", "errors", None],
        ["Readable DATA symbol errors", "Message bit errors", "Exact recovered messages"],
        ["6,661 readable cells", "18,848 message bits", "31 reviewed capture groups"]):
    values = []
    for model in ("raw", "selected"):
        if scope == "readable":
            value = evaluation["metrics"][model][scope][field]
        elif scope:
            value = evaluation["metrics"][model][scope]["bit_roles"]["bitstream"][field]
        else:
            value = evaluation["exact_messages"][model]["reviewed"]
        values.append(value)
    bars = ax.bar(["Raw RGB", "Calibrated"], values, color=["#64748b", "#0f766e"], width=.55)
    ax.bar_label(bars, padding=5, fontsize=16, weight="bold")
    ax.set_ylim(0, max(values)*1.27)
    ax.set_title(title, fontsize=12, pad=12)
    ax.set_xlabel(denominator, labelpad=12)
    ax.grid(axis="y", alpha=.15)
    ax.set_axisbelow(True)
fig.suptitle("RGB calibration evaluated with capture-group separation", fontsize=16, weight="bold")
fig.text(.5, .015, "Same training protocol • test group excluded • ambiguous cells excluded from training",
         ha="center", fontsize=10)
fig.tight_layout(rect=(0, .07, 1, .92))
fig.savefig(OUT / "rgb_grouped_comparison.png", dpi=170)
plt.close(fig)

labels = ["Black", "Blue", "Green", "Cyan", "Red", "Magenta", "Yellow", "White"]
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
for ax, model, title in zip(axes, ["raw", "selected"], ["Raw RGB", "Calibrated RGB"]):
    counts = np.array(evaluation["metrics"][model]["readable"]["confusion_matrix"])
    assert counts.sum() == 6661
    percentages = counts / counts.sum(axis=1, keepdims=True) * 100
    ax.imshow(percentages, vmin=0, vmax=100, cmap="Blues")
    for i in range(8):
        for j in range(8):
            ax.text(j, i, str(counts[i, j]), ha="center", va="center",
                    color="white" if percentages[i, j] > 60 else "#334155", fontsize=10)
    errors = int(counts.sum()-counts.trace())
    ax.set_title(f"{title} • {errors} errors", pad=12)
    ax.set_xticks(range(8), labels, rotation=45, ha="right")
    ax.set_yticks(range(8), labels)
    ax.set_xlabel("Predicted colour")
    ax.set_ylabel("Reviewed colour")
fig.suptitle("Readable DATA cells across 31 held-out capture groups", fontsize=16, weight="bold")
fig.text(.5, .01, "Labels show cell counts; shading shows percentage within each true-colour row.",
         ha="center", fontsize=10)
fig.tight_layout(rect=(0, .04, 1, .93))
fig.savefig(OUT / "rgb_confusion_comparison.png", dpi=170)
plt.close(fig)

base = ROOT / "sim/rgb_full_20261128"
with (base / "rtl_cells.csv").open() as stream:
    rows = list(csv.DictReader(stream))
rtl = np.array([[int(row[f"score_{c}"]) for c in range(8)] for row in rows], dtype=np.int64)
vectors = [line.split() for line in (base / "vectors/cells.mem").read_text().splitlines()]
expected = np.array([[int(v, 16) for v in row[4:]] for row in vectors], dtype=np.int64)
expected = np.where(expected >= 1 << 32, expected - (1 << 33), expected)
assert rtl.shape == expected.shape == (23040, 8)
assert np.array_equal(rtl, expected)
assert all(int(row["symbol"]) == int(vector[3], 16) for row, vector in zip(rows, vectors))
for row, vector in zip(rows, vectors):
    assert [int(row["sum_"+c]) for c in "RGB"] == [int(v, 16) for v in vector[:3]]
fig, axes = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1, 1.2]})
x = expected.ravel()
axes[0].scatter(x/1e9, rtl.ravel()/1e9, s=2, alpha=.13, color="#0f766e", rasterized=True)
lo, hi = x.min()/1e9, x.max()/1e9
axes[0].plot([lo, hi], [lo, hi], "--", color="#334155", lw=1, label="Exact equality")
axes[0].set(xlabel="Integer reference score (× 1e9)", ylabel="Recorded XSim score (× 1e9)",
            title="184,320 recorded class scores")
axes[0].legend(loc="upper left")
axes[0].grid(alpha=.15)
manifest = json.loads((base / "vectors/manifest.json").read_text())
groups = [frame["source_key"].split("/")[0] for frame in manifest["frames"]]
assert len(groups) == 360 and len(set(groups)) == 60
assert all(len(set(groups[i:i+6])) == 1 for i in range(0, 360, 6))
counts = (rtl != expected).sum(axis=1).reshape(60, 6, 64).sum(axis=(1, 2))
axes[1].plot(np.arange(1,61), counts, "o", color="#0f766e", markersize=4)
axes[1].set(xlabel="Capture-group position in simulation manifest", ylabel="Score mismatches",
            title="Zero score mismatches in every capture group", ylim=(-.15,1), yticks=[0,1])
axes[1].grid(alpha=.15)
fig.suptitle("Simulated RGB sampler and classifier • XSim recorded output", fontsize=16, weight="bold")
fig.text(.5, .015, "360 frames • 6,912,000 pixels • 23,040 cells • software-rectified input",
         ha="center", fontsize=11)
fig.tight_layout(rect=(0,.07,1,.92))
fig.savefig(OUT / "rgb_xsim_verification.png", dpi=170)
plt.close(fig)
print("Rendered 3 figures; verified all recorded sums, symbols and signed 33-bit scores.")
