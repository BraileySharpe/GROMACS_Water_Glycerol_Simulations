#!/usr/bin/env python3
"""
Plot GROMACS .xvg files (time on x-axis) AND print simple tail stats:

- Mean and std over the last 50% of samples
- Linear drift slope over the last 50% (units: y per ps)

Data/outputs:
- Reads .xvg inputs from:   ./data/
- Saves plots (.png) to:    ./images/

Defaults (if no args):
  npt_temp.xvg, npt_press.xvg, npt_density.xvg, npt_volume.xvg, npt_etot.xvg

Run:
  python plot_and_stats.py
Or:
  python plot_and_stats.py npt_temp.xvg npt_press.xvg npt_density.xvg npt_volume.xvg npt_etot.xvg
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


def read_xvg(path: Path):
    t = []
    y = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("#") or line.startswith("@"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                try:
                    t.append(float(parts[0]))
                    y.append(float(parts[1]))
                except ValueError:
                    continue
    if not t:
        raise ValueError(f"No data found in {path}")
    return np.array(t, dtype=float), np.array(y, dtype=float)


def slope_least_squares(t: np.ndarray, y: np.ndarray) -> float:
    """Fit y = a*t + b; return a (units: y per ps)."""
    A = np.vstack([t, np.ones_like(t)]).T
    a, _b = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(a)


def tail_stats(t: np.ndarray, y: np.ndarray, tail_fraction: float = 0.5):
    n = len(y)
    cut = int((1.0 - tail_fraction) * n)
    t_tail = t[cut:]
    y_tail = y[cut:]
    mean = float(np.mean(y_tail))
    std = float(np.std(y_tail, ddof=0))
    slope = slope_least_squares(t_tail, y_tail)  # y per ps
    return {
        "tail_fraction": tail_fraction,
        "t_start": float(t[0]),
        "t_end": float(t[-1]),
        "n_total": n,
        "n_tail": len(y_tail),
        "mean_tail": mean,
        "std_tail": std,
        "min_tail": float(np.min(y_tail)),
        "max_tail": float(np.max(y_tail)),
        "slope_tail": slope,
    }


def plot_series(t: np.ndarray, y: np.ndarray, title: str, ylabel: str, out_png: Path):
    plt.figure()
    plt.plot(t, y)
    plt.xlabel("Time (ps)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()


def main():
    root_dir = Path(__file__).resolve().parent
    data_dir = root_dir / "data"
    images_dir = root_dir / "images"

    if not data_dir.exists() or not data_dir.is_dir():
        raise FileNotFoundError(f"Expected data directory at: {data_dir}")

    # Ensure output dir exists
    images_dir.mkdir(parents=True, exist_ok=True)

    # Defaults if no args
    if len(sys.argv) == 1:
        filenames = [
            "npt_temp.xvg",
            "npt_press.xvg",
            "npt_density.xvg",
            "npt_volume.xvg",
            "npt_etot.xvg",
        ]
    else:
        filenames = sys.argv[1:]

    labels = {
        "temp": "Temperature (K)",
        "press": "Pressure (bar)",
        "density": "Density (kg/m^3)",
        "volume": "Volume (nm^3)",
        # total energy is typically kJ/mol in GROMACS energy output
        "etot": "Total Energy (kJ/mol)",
        "total": "Total Energy (kJ/mol)",
        "energy": "Energy (kJ/mol)",
    }

    # Resolve paths and read
    series = []
    for fn in filenames:
        p = (data_dir / fn).resolve()
        if not p.exists():
            raise FileNotFoundError(f"Missing file: {p} (looked in {data_dir})")

        t, y = read_xvg(p)

        # Guess y-label from filename stem
        lower = p.stem.lower()
        ylabel = "Value"
        for key, lab in labels.items():
            if key in lower:
                ylabel = lab
                break

        # Plot to ./images/<stem>.png
        out_png = images_dir / f"{p.stem}.png"
        plot_series(t, y, p.name, ylabel, out_png)

        # Stats
        stats = tail_stats(t, y, tail_fraction=0.5)
        series.append((p.name, ylabel, stats))

    # Print summary table
    print("\nTail stats (last 50% of trajectory):")
    print(
        "File".ljust(22),
        "Mean".rjust(14),
        "Std".rjust(14),
        "Min".rjust(14),
        "Max".rjust(14),
        "Slope(y/ps)".rjust(14),
    )
    print("-" * 92)
    for name, _ylabel, st in series:
        print(
            name.ljust(22),
            f"{st['mean_tail']:.6g}".rjust(14),
            f"{st['std_tail']:.6g}".rjust(14),
            f"{st['min_tail']:.6g}".rjust(14),
            f"{st['max_tail']:.6g}".rjust(14),
            f"{st['slope_tail']:.6g}".rjust(14),
        )
    print(f"\nPlots saved to: {images_dir}\n")


if __name__ == "__main__":
    main()