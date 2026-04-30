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
    print(f"Mean Pressure:  {np.mean(values):.5f}")
    print(f"Min Pressure:   {np.min(values):.5f}")
    print(f"Max Pressure:   {np.max(values):.5f}")
    print(f"Std Deviation:  {np.std(values):.5f}")


def main():
    npt_file = DATA_DIR / "npt_press.xvg"
    prod_file = DATA_DIR / "prod_press.xvg"

    npt_t, npt_press = read_xvg(npt_file)
    prod_t, prod_press = read_xvg(prod_file)

    compute_stats("NPT", npt_press)
    compute_stats("PROD", prod_press)

    prod_t_offset = prod_t + npt_t[-1]

    full_time = np.concatenate([npt_t, prod_t_offset])
    full_press = np.concatenate([npt_press, prod_press])

    compute_stats("FULL RUN", full_press)

    plt.figure(figsize=(10, 6))

    plt.plot(npt_t, npt_press, label="NPT", linewidth=1.5)
    plt.plot(prod_t_offset, prod_press, label="PROD", linewidth=1.5)

    plt.axvline(npt_t[-1], linestyle="--", color="black", alpha=0.7)

    plt.xlabel("Time (ps)")
    plt.ylabel("Pressure")
    plt.title("Pressure Evolution (NPT → PROD)")
    plt.legend()

    output_path = OUTPUT_DIR / "pressure_full_timeline.png"
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"\nPlot saved to: {output_path.resolve()}")


if __name__ == "__main__":
    main()
