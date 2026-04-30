import matplotlib.pyplot as plt

def read_xvg(filename):
    x = []
    y = []

    with open(filename, "r") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith("#") or line.startswith("@"):
                continue

            parts = line.split()
            x.append(float(parts[0]))
            y.append(float(parts[1]))

    return x, y


def main():
    filename = "npt5_density.xvg"

    time, density = read_xvg(filename)

    plt.figure()
    plt.plot(time, density)

    plt.xlabel("Time (ps)")
    plt.ylabel("Density (kg/m³)")
    plt.title("NPT Density vs Time")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()