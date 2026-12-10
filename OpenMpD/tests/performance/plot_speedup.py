import argparse
import csv
from math import ceil, sqrt

import matplotlib.pyplot as plt


def plot_case(ax, name, rows, time_column):
    baseline = [float(row[time_column]) for row in rows if row["variant"] == "seq"]
    if len(baseline) != 1:
        raise ValueError(f"{name}: expected one sequential result")

    ticks = set()
    for variant, column, label, style in [
        ("omp", "threads", "OpenMP", "o-"),
        ("ompd", "application_processes", "OpenMPD", "s--"),
    ]:
        points = sorted(
            (int(row[column]), baseline[0] / float(row[time_column]))
            for row in rows if row["variant"] == variant
        )
        if not points:
            raise ValueError(f"{name}: missing {label} results")
        workers, speedup = zip(*points)
        ax.plot(workers, speedup, style, label=label, markersize=4)
        ticks.update(workers)

    ax.set_title(name)
    ax.set_xticks(sorted(ticks))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)


def main():
    parser = argparse.ArgumentParser(description="Plot speedup from an OpenMPD campaign.")
    parser.add_argument("csv_file")
    parser.add_argument("cases", nargs="*", help="benchmark names (default: all)")
    parser.add_argument("--metric", choices=("total", "calculation"), default="total")
    parser.add_argument("-o", "--output", default="speedup.pdf")
    args = parser.parse_args()

    time_column = "mean_seconds" if args.metric == "total" else "calculation_mean_seconds"
    benchmarks = {}
    with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            benchmarks.setdefault(row["benchmark"], []).append(row)

    if not benchmarks:
        parser.error("empty campaign")
    names = args.cases or list(benchmarks)
    columns = min(4, ceil(sqrt(len(names))))
    rows = ceil(len(names) / columns)
    fig, axes = plt.subplots(rows, columns, squeeze=False, sharey=True,
                             figsize=(3.6 * columns, 3 * rows), constrained_layout=True)
    for ax, name in zip(axes.flat, names):
        if name not in benchmarks:
            parser.error(f"unknown benchmark: {name}")
        plot_case(ax, name, benchmarks[name], time_column)
    for ax in list(axes.flat)[len(names):]:
        ax.remove()

    axes[0, 0].legend()
    fig.supxlabel("Threads or computation processes")
    fig.supylabel(f"Speedup ({args.metric} time)")
    fig.savefig(args.output)
    plt.close(fig)


if __name__ == "__main__":
    main()
