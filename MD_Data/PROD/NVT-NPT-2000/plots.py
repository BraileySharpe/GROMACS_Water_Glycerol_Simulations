from pathlib import Path
import subprocess
from datetime import datetime

SCRIPTS = [
    "temperature.py",
    "density.py",
    "pressure.py",
    "etot.py",
    "volume.py"
]

OUTPUT_FILE = Path("stats.txt")


def run_script(script_name):
    """Run a Python script and capture its output"""
    try:
        result = subprocess.run(
            ["python", script_name],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"ERROR running {script_name}:\n{e.stderr}\n"


def main():
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        # Header
        f.write("=== Simulation Statistics Report ===\n")
        f.write(f"Generated on: {datetime.now()}\n\n")

        for script in SCRIPTS:
            f.write(f"===== {script.upper()} =====\n")

            output = run_script(script)

            f.write(output)
            f.write("\n\n")

    print(f"Full report saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()