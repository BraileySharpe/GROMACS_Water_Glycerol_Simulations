from pathlib import Path
import matplotlib.pyplot as plt


def read_xvg(filepath: Path):
    x_vals = []
    y_vals = []

    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith("#") or line.startswith("@"):
                continue

            parts = line.split()
            if len(parts) >= 2:
                x_vals.append(float(parts[0]))
                y_vals.append(float(parts[1]))

    return x_vals, y_vals


def main():
    base_dir = Path(".")

    files = {
        "1000": {
            "npt": base_dir / "npt_density_1000.xvg",
            "prod": base_dir / "prod_density_1000.xvg",
        },
        "2000": {
            "npt": base_dir / "npt_density_2000.xvg",
            "prod": base_dir / "prod_density_2000.xvg",
        },
        "4000": {
            "npt": base_dir / "npt_density_4000.xvg",
            "prod": base_dir / "prod_density_4000.xvg",
        },
    }

    colors = {
        "1000": "#1f77b4",
        "2000": "#ff7f0e",
        "4000": "#2ca02c",
    }

    plt.figure(figsize=(12, 7))

    all_densities = []
    phase_boundary = None

    for system_name, phase_files in files.items():
        npt_time, npt_density = read_xvg(phase_files["npt"])
        prod_time, prod_density = read_xvg(phase_files["prod"])

        if not npt_time or not prod_time:
            print(f"Skipping {system_name}: missing data.")
            continue

        npt_end_time = npt_time[-1]

        # Use the first system as the shared boundary
        if phase_boundary is None:
            phase_boundary = npt_end_time

        prod_time_shifted = [t + npt_end_time for t in prod_time]

        combined_time = npt_time + prod_time_shifted
        combined_density = npt_density + prod_density

        all_densities.extend(combined_density)

        plt.plot(
            combined_time,
            combined_density,
            linewidth=2,
            color=colors[system_name],
            label=system_name
        )

    if not all_densities:
        print("No data found.")
        return

    ymin = min(all_densities)
    ymax = max(all_densities)

    # Single global phase boundary
    if phase_boundary is not None:
        plt.axvline(
            x=phase_boundary,
            color="black",
            linestyle=":",
            linewidth=1.8,
            alpha=0.8
        )

        plt.text(
            phase_boundary,
            ymax - 0.03 * (ymax - ymin),
            "NPT → PROD",
            color="black",
            fontsize=10,
            ha="center",
            va="top",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=2)
        )

    plt.xlabel("Combined Time (ps)")
    plt.ylabel("Density (kg/m³)")
    plt.title("Combined NPT and Production Density Profiles")

    # Legend bottom right
    plt.legend(loc="lower right", title="System Size")

    plt.grid(True, linestyle=":", alpha=0.5)
    plt.tight_layout()

    output_path = base_dir / "combined_density_plot.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.show()

    print(f"Saved plot to: {output_path.resolve()}")


if __name__ == "__main__":
    main()