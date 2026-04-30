from pathlib import Path
import matplotlib.pyplot as plt


def read_xvg(filepath: Path):
    x_vals = []
    y_vals = []
    x_label = None
    y_label = None

    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            if line.startswith("@"):
                if 'xaxis  label "' in line:
                    x_label = line.split('xaxis  label "', 1)[1].rsplit('"', 1)[0]
                elif 'yaxis  label "' in line:
                    y_label = line.split('yaxis  label "', 1)[1].rsplit('"', 1)[0]
                continue

            if line.startswith("#"):
                continue

            parts = line.split()
            if len(parts) < 2:
                continue

            try:
                x_vals.append(float(parts[0]))
                y_vals.append(float(parts[1]))
            except ValueError:
                continue

    return x_vals, y_vals, x_label, y_label


def find_highest_peak(x_vals, y_vals):
    """
    Finds the highest y-value in the dataset and returns its x and y coordinates.
    """
    if not x_vals or not y_vals:
        return None, None

    max_index = max(range(len(y_vals)), key=lambda i: y_vals[i])
    return x_vals[max_index], y_vals[max_index]


def plot_all_xvg_files():
    base_dir = Path(".")
    rdf_dir = base_dir / "rdfs"
    output_dir = base_dir / "rdf_images"

    output_dir.mkdir(parents=True, exist_ok=True)

    xvg_files = sorted(rdf_dir.glob("*.xvg"))

    if not xvg_files:
        print(f"No .xvg files found in: {rdf_dir.resolve()}")
        return

    for xvg_file in xvg_files:
        x_vals, y_vals, x_label, y_label = read_xvg(xvg_file)

        if not x_vals or not y_vals:
            print(f"Skipping {xvg_file.name}: no readable data found.")
            continue

        plt.figure(figsize=(8, 5))
        plt.plot(x_vals, y_vals, linewidth=2)

        plt.title(xvg_file.stem)
        plt.xlabel(x_label if x_label else "r (nm)")
        plt.ylabel(y_label if y_label else "g(r)")
        plt.grid(True, alpha=0.3)

        peak_x, peak_y = find_highest_peak(x_vals, y_vals)

        if peak_x is not None:
            plt.scatter(peak_x, peak_y)

            label = f"r = {peak_x:.3f} nm\n" \
                    f"g(r) = {peak_y:.3f}"

            plt.annotate(
                label,
                xy=(peak_x, peak_y),
                xytext=(peak_x + 0.05, peak_y),
                arrowprops=dict(arrowstyle="->"),
                fontsize=9
            )

        plt.tight_layout()

        output_path = output_dir / f"{xvg_file.stem}.png"
        plt.savefig(output_path, dpi=300)
        plt.close()

        print(f"Saved: {output_path}")


if __name__ == "__main__":
    plot_all_xvg_files()