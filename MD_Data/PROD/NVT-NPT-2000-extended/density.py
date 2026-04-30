from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


DATA_DIR = Path("data")
OUTPUT_DIR = Path("images")
OUTPUT_DIR.mkdir(exist_ok=True)


def read_xvg(filepath: Path):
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
    print(f"\n--- {label} Stats ---")
    print(f"Mean Density: {np.mean(values):.5f}")
    print(f"Min Density:  {np.min(values):.5f}")
    print(f"Max Density:  {np.max(values):.5f}")
    print(f"Std Deviation:{np.std(values):.5f}")


def main():
    # Files
    npt_file = DATA_DIR / "npt_density.xvg"
    prod_file = DATA_DIR / "prod_density.xvg"

    # Read data
    npt_t, npt_density = read_xvg(npt_file)
    prod_t, prod_density = read_xvg(prod_file)

    # Stats per phase
    compute_stats("NPT", npt_density)
    compute_stats("PROD", prod_density)

    # Offset PROD time to follow NPT
    prod_t_offset = prod_t + npt_t[-1]

    # Combine
    full_time = np.concatenate([npt_t, prod_t_offset])
    full_density = np.concatenate([npt_density, prod_density])

    # Full stats
    compute_stats("FULL RUN", full_density)

    # Plot
    plt.figure(figsize=(10, 6))

    plt.plot(npt_t, npt_density, label="NPT", linewidth=1.5)
    plt.plot(prod_t_offset, prod_density, label="PROD", linewidth=1.5)

    # Boundary
    plt.axvline(npt_t[-1], linestyle="--", color="black", alpha=0.7)

    plt.xlabel("Time (ps)")
    plt.ylabel("Density")
    plt.title("Density Evolution (NPT → PROD)")
    plt.legend()

    # Save
    output_path = OUTPUT_DIR / "density_full_timeline.png"
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"\nPlot saved to: {output_path.resolve()}")


if __name__ == "__main__":
    main()