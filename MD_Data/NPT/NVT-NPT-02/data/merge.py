#!/usr/bin/env python3
"""
merge_xvg_pairs.py

Merges pairs of GROMACS .xvg files where *_01 is the beginning and *_02 continues it.
Keeps the header from *_01 and appends only new data rows from *_02 (skipping any
overlapping/duplicate time points).

Input files expected in the current directory:
  npt_density_01.xvg, npt_density_02.xvg, ...
Outputs:
  npt_density.xvg, ...

Usage:
  python merge_xvg_pairs.py
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple, Optional

PAIRS = [
    ("npt_density_01.xvg", "npt_density_02.xvg", "npt_density.xvg"),
    ("npt_press_01.xvg",   "npt_press_02.xvg",   "npt_press.xvg"),
    ("npt_temp_01.xvg",    "npt_temp_02.xvg",    "npt_temp.xvg"),
    ("npt_etot_01.xvg",    "npt_etot_02.xvg",    "npt_etot.xvg"),
    ("npt_volume_01.xvg",  "npt_volume_02.xvg",  "npt_volume.xvg"),
]

def _split_xvg(path: Path) -> Tuple[List[str], List[str], Optional[float]]:
    """
    Returns (header_lines, data_lines, last_x_value).
    Header lines include lines starting with '@' or '#', plus any blank lines
    that appear before the first data line.
    Data lines are the numeric rows (kept as original strings).
    """
    header: List[str] = []
    data: List[str] = []
    last_x: Optional[float] = None
    seen_data = False

    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            raw = line.rstrip("\n")

            stripped = raw.strip()
            is_header = stripped.startswith("@") or stripped.startswith("#")

            if not seen_data:
                # Still in header region (until we hit the first numeric row)
                if is_header or stripped == "":
                    header.append(raw)
                    continue

            # Past header region: treat as data if it parses numerically
            # (skip empty lines silently)
            if stripped == "":
                continue

            parts = stripped.split()
            try:
                x = float(parts[0])
                # Ensure the rest of columns are numeric too (best-effort)
                for p in parts[1:]:
                    float(p)
            except ValueError:
                # Non-numeric line after data started; keep it as header-ish metadata
                # (rare, but safer than discarding)
                header.append(raw)
                continue

            seen_data = True
            data.append(raw)
            last_x = x

    return header, data, last_x


def merge_two_xvg(xvg1: Path, xvg2: Path, out: Path) -> None:
    header1, data1, last_x1 = _split_xvg(xvg1)
    _,       data2, _       = _split_xvg(xvg2)

    if last_x1 is None:
        raise ValueError(f"{xvg1} contains no numeric data rows to merge.")

    # Append only rows from file2 whose x-value is strictly greater than last_x1
    # This avoids duplicates if file2 repeats the final frame of file1.
    appended: List[str] = []
    for row in data2:
        parts = row.strip().split()
        if not parts:
            continue
        try:
            x = float(parts[0])
        except ValueError:
            continue
        if x > last_x1:
            appended.append(row)

    # Write output: header from file1 + data1 + appended
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for h in header1:
            f.write(h + "\n")
        # Ensure a clean separation (optional)
        if header1 and header1[-1].strip() != "":
            # Add a blank line after header for readability (xvg tolerant)
            f.write("\n")
        for row in data1:
            f.write(row + "\n")
        for row in appended:
            f.write(row + "\n")

    print(f"Wrote {out}  (kept {len(data1)} rows, appended {len(appended)} rows)")


def main() -> None:
    for a, b, out_name in PAIRS:
        xvg1 = Path(a)
        xvg2 = Path(b)
        out = Path(out_name)

        if not xvg1.exists():
            raise FileNotFoundError(f"Missing input file: {xvg1}")
        if not xvg2.exists():
            raise FileNotFoundError(f"Missing input file: {xvg2}")

        merge_two_xvg(xvg1, xvg2, out)


if __name__ == "__main__":
    main()