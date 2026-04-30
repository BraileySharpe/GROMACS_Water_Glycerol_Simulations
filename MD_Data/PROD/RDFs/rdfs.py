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
                try:
                    x_vals.append(float(parts[0]))
                    y_vals.append(float(parts[1]))
                except ValueError:
                    continue

    return x_vals, y_vals


def main():
    base_dir = Path(".")

    systems = {
        "1000": base_dir / "1000",
        "2000": base_dir / "2000",
        "4000": base_dir / "4000",
        # "2000-extended": base_dir / "2000-extended",
    }

    rdf_files = {
        "OA-OA": "rdf_OA_OA.xvg",
        "OA-OB": "rdf_OA_OB.xvg",
        "OB-OB": "rdf_OB_OB.xvg",
        "OA-OW": "rdf_OA_OW.xvg",
        "OW-OW": "rdf_OW_OW.xvg",
    }

    colors = {
        "1000": "tab:blue",
        "2000": "tab:orange",
        "4000": "tab:green",
        "2000-extended": "tab:red",
    }

    output_dir = base_dir / "rdf_comparison_plots"
    output_dir.mkdir(exist_ok=True)

    for rdf_label, rdf_filename in rdf_files.items():
        plt.figure(figsize=(10, 6))

        plotted_any = False

        for system_name, system_path in systems.items():
            filepath = system_path / rdf_filename

            if not filepath.exists():
                print(f"Missing file: {filepath}")
                continue

            x_vals, y_vals = read_xvg(filepath)

            if not x_vals or not y_vals:
                print(f"No usable data in: {filepath}")
                continue

            plt.plot(
                x_vals,
                y_vals,
                label=system_name,
                color=colors[system_name],
                linewidth=2
            )
            plotted_any = True

        plt.axhline(y=1.0, color="black", linewidth=0.8)

        plt.title(f"RDF Comparison: {rdf_label}")
        plt.xlabel("r (nm)")
        plt.ylabel("g(r)")
        plt.legend(loc="upper right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.ylim(0, 10)

        output_path = output_dir / f"rdf_comparison_{rdf_label.replace('-', '_')}.png"
        plt.savefig(output_path, dpi=300)
        plt.close()

        if plotted_any:
            print(f"Saved plot: {output_path}")
        else:
            print(f"No data plotted for {rdf_label}")


if __name__ == "__main__":
    main()