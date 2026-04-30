from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


DATA_DIR = Path("data")
OUTPUT_DIR = Path("images")
OUTPUT_DIR.mkdir(exist_ok=True)


def read_xvg(filepath: Path):
    """
    Reads a GROMACS .xvg file and returns:
    - time (ps)
    - values
    """
    x_vals = []
    y_vals = []

    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith(("#", "@")):
                continue

            parts = line.split()
            if len(parts) >= 2:
                x_vals.append(float(parts[0]))
                y_vals.append(float(parts[1]))

    return np.array(x_vals), np.array(y_vals)


def compute_stats(label, values):
    """Print useful statistics for a dataset"""
    print(f"\n--- {label} Stats ---")
    print(f"Mean Temperature: {np.mean(values):.3f} K")
    print(f"Min Temperature:  {np.min(values):.3f} K")
    print(f"Max Temperature:  {np.max(values):.3f} K")
    print(f"Std Deviation:    {np.std(values):.3f} K")


def main():
    # File paths
    nvt_file = DATA_DIR / "nvt_temp.xvg"
    npt_file = DATA_DIR / "npt_temp.xvg"
    prod_file = DATA_DIR / "prod_temp.xvg"

    # Read data
    nvt_t, nvt_temp = read_xvg(nvt_file)
    npt_t, npt_temp = read_xvg(npt_file)
    prod_t, prod_temp = read_xvg(prod_file)

    # Compute stats per phase
    compute_stats("NVT", nvt_temp)
    compute_stats("NPT", npt_temp)
    compute_stats("PROD", prod_temp)

    # Offset time so it's continuous
    npt_t_offset = npt_t + nvt_t[-1]
    prod_t_offset = prod_t + npt_t_offset[-1]

    # Combine all
    full_time = np.concatenate([nvt_t, npt_t_offset, prod_t_offset])
    full_temp = np.concatenate([nvt_temp, npt_temp, prod_temp])

    # Global stats
    compute_stats("FULL RUN", full_temp)

    # Plot
    plt.figure(figsize=(10, 6))

    # Plot each phase separately with different colors
    plt.plot(nvt_t, nvt_temp, label="NVT", linewidth=1.5)
    plt.plot(npt_t_offset, npt_temp, label="NPT", linewidth=1.5)
    plt.plot(prod_t_offset, prod_temp, label="PROD", linewidth=1.5)

    # Phase boundaries
    plt.axvline(nvt_t[-1], linestyle="--", color="black", alpha=0.7)
    plt.axvline(npt_t_offset[-1], linestyle="--", color="black", alpha=0.7)

    plt.xlabel("Time (ps)")
    plt.ylabel("Temperature (K)")
    plt.title("Temperature Evolution (NVT → NPT → PROD)")
    plt.legend()

    # Save figure
    output_path = OUTPUT_DIR / "temperature_full_timeline.png"
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"\nPlot saved to: {output_path.resolve()}")


if __name__ == "__main__":
    main()