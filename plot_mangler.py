#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# NOTE: Copiloted
OUTPUT = Path("plots")
EXPERIMENTS = [
    ("sensor_count", "num_stas", "Number of sensors", "Sensor density"),
    ("coverage", "radius_m", "Deployment radius (m)", "Coverage"),
    ("transmit_power", "tx_power_dbm", "Transmit power (dBm)", "Transmission power"),
]


# NOTE: Copiloted
def read_data(filename):
    with filename.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file, delimiter=";"))


def plot_experiment(rows, name, x_col, x_label, title):
    runs = {}
    settings = {}
    for row in rows:
        run = int(row["run"])
        x = float(row[x_col])
        pdr = float(row["pdr"]) * 100.0
        runs.setdefault(run, []).append((x, pdr))
        settings.setdefault(x, []).append(pdr)
    fig, ax = plt.subplots(figsize=(7, 4.5))

    # NOTE: Copiloted
    for run, points in sorted(runs.items()):
        points.sort()
        ax.plot(
            [p[0] for p in points],
            [p[1] for p in points],
            marker="o",
            label=f"Run {run}",
        )

    ax.set_title(f"{title}: Packet Delivery Ratio")
    ax.set_xlabel(x_label)
    ax.set_ylabel("PDR (%)")
    ax.set_ylim(0, 105)
    ax.set_xticks(sorted(settings))
    ax.grid(True, alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT / f"{name}_pdr.pdf")
    plt.close(fig)

    # NOTE: Copiloted
    print(f"\n{title}: PDR across runs (%)")
    print(f"{x_label:>22}  Mean    Median    Min     Max")
    for x, values in sorted(settings.items()):
        sample = np.asarray(values)
        # Mean = sum(PDR values) / number of runs.
        mean = np.mean(sample)
        # Median = middle PDR value after sorting the runs.
        median = np.median(sample)
        # Minimum and maximum = lowest and highest observed run PDR.
        low, high = np.min(sample), np.max(sample)
        print(f"{x:22g}  {mean:6.2f}  {median:7.2f}  " f"{low:6.2f}  {high:6.2f}")


def main():
    # NOTE: Copiloted
    parser = argparse.ArgumentParser(description="Plot ns-3 PDR by run.")
    parser.add_argument("sensor_count", type=Path)
    parser.add_argument("coverage", type=Path)
    parser.add_argument("transmit_power", type=Path)
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    for name, x_column, x_label, title in EXPERIMENTS:
        rows = read_data(getattr(args, name))
        if not rows:
            raise ValueError(f"No results for {name}")
        plot_experiment(rows, name, x_column, x_label, title)
        print(f'Saved: {OUTPUT / (name + "_pdr.pdf")}')


if __name__ == "__main__":
    main()
