from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import savgol_filter


DATA_FILE = Path("data") / "npt_density.xvg"
OUTPUT_DIR = Path("images")
OUTPUT_FILE = OUTPUT_DIR / "npt_density_plateau.png"

# --- Smoothing and plateau settings ---
SMOOTH_WINDOW = 351          # must be odd
SMOOTH_POLY_ORDER = 3
SLOPE_THRESHOLD = 0.007      # adjust higher for earlier plateau, lower for later
MIN_CONSECUTIVE_POINTS = 25  # how long slope must remain small


def read_xvg(filepath: Path) -> tuple[np.ndarray, np.ndarray]:
    x_vals = []
    y_vals = []

    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()

            if not line or line.startswith(("#", "@")):
                continue

            parts = line.split()
            if len(parts) < 2:
                continue

            try:
                x_vals.append(float(parts[0]))
                y_vals.append(float(parts[1]))
            except ValueError:
                print(f"Skipping non-numeric line {line_number}: {line}")

    if not x_vals:
        raise ValueError(f"No numeric data found in {filepath}")

    return np.array(x_vals), np.array(y_vals)


def smooth_data(values: np.ndarray, window: int, poly_order: int) -> np.ndarray:
    if window >= len(values):
        window = len(values) - 1
    if window % 2 == 0:
        window -= 1
    if window < poly_order + 2:
        window = poly_order + 3
        if window % 2 == 0:
            window += 1

    return savgol_filter(values, window_length=window, polyorder=poly_order)


def find_plateau_by_slope(
    time_ps: np.ndarray,
    smooth_density: np.ndarray,
    slope_threshold: float,
    min_consecutive_points: int,
) -> dict:
    slope = np.gradient(smooth_density, time_ps)

    plateau_idx = None
    for i in range(len(slope) - min_consecutive_points + 1):
        window = np.abs(slope[i:i + min_consecutive_points])
        if np.all(window <= slope_threshold):
            plateau_idx = i
            break

    if plateau_idx is None:
        plateau_idx = len(time_ps) - 1

    return {
        "plateau_idx": plateau_idx,
        "plateau_time": float(time_ps[plateau_idx]),
        "plateau_density": float(smooth_density[plateau_idx]),
        "slope_at_plateau": float(slope[plateau_idx]),
        "slope": slope,
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    time_ps, density = read_xvg(DATA_FILE)
    smooth_density = smooth_data(density, SMOOTH_WINDOW, SMOOTH_POLY_ORDER)

    result = find_plateau_by_slope(
        time_ps=time_ps,
        smooth_density=smooth_density,
        slope_threshold=SLOPE_THRESHOLD,
        min_consecutive_points=MIN_CONSECUTIVE_POINTS,
    )

    plateau_idx = result["plateau_idx"]
    plateau_time = result["plateau_time"]
    plateau_density = result["plateau_density"]
    slope_at_plateau = result["slope_at_plateau"]
    slope = result["slope"]

    print("\n--- NPT Density Plateau Analysis ---")
    print(f"Data file:                  {DATA_FILE}")
    print(f"Number of points:           {len(density)}")
    print(f"Run start time:             {time_ps[0]:.3f} ps")
    print(f"Run end time:               {time_ps[-1]:.3f} ps")
    print(f"Overall mean density:       {np.mean(density):.5f}")
    print(f"Overall std density:        {np.std(density):.5f}")
    print(f"Smoothing window:           {SMOOTH_WINDOW}")
    print(f"Smoothing polynomial order: {SMOOTH_POLY_ORDER}")
    print(f"Slope threshold used:       {SLOPE_THRESHOLD:.6f}")
    print(f"Min consecutive points:     {MIN_CONSECUTIVE_POINTS}")
    print(f"Plateau starts at:          {plateau_time:.3f} ps")
    print(f"Plateau density:            {plateau_density:.5f}")
    print(f"Slope at plateau:           {slope_at_plateau:.6f}")
    print(f"Mean density after plateau: {np.mean(density[plateau_idx:]):.5f}")
    print(f"Std density after plateau:  {np.std(density[plateau_idx:]):.5f}")
    print(f"Suggested discard time:     {plateau_time:.3f} ps")
    print(f"Usable equilibrated time:   {time_ps[-1] - plateau_time:.3f} ps")

    plt.figure(figsize=(12, 6))

    plt.plot(time_ps, density, label="Raw density", alpha=0.4, linewidth=1.0)
    plt.plot(time_ps, smooth_density, label="Smoothed density", linewidth=2.0)

    plt.scatter(
        [plateau_time],
        [plateau_density],
        s=90,
        zorder=5,
        label="Detected plateau point",
    )

    plt.axvline(
        plateau_time,
        linestyle="--",
        linewidth=1.2,
        label="Plateau start",
    )

    plt.xlabel("Time (ps)")
    plt.ylabel("Density")
    plt.title("NPT Density Plateau Detection (Slope-Based)")
    plt.legend()
    plt.tight_layout()

    plt.savefig(OUTPUT_FILE, dpi=300)
    plt.close()

    print(f"\nPlot saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}")
        raise