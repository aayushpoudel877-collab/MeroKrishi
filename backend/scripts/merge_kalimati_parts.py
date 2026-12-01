"""Rebuild the complete source CSV from the committed CSV parts."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTS_DIR = ROOT / "data/raw/kalimati_source_parts"
OUTPUT_PATH = ROOT / "data/raw/kalimati_tarkari_full_2013_2021.csv"
EXPECTED_ROWS = 197_161


def rebuild_source_csv(
    parts_dir: str | Path,
    output_path: str | Path,
    expected_rows: int = EXPECTED_ROWS,
) -> int:
    source_dir = Path(parts_dir)
    destination = Path(output_path)
    part_paths = sorted(source_dir.glob("part_*.csv"))
    if len(part_paths) != 20:
        raise ValueError(f"Expected 20 source parts, found {len(part_paths)}")

    expected_header = None
    row_count = 0
    with destination.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        for part_path in part_paths:
            with part_path.open(encoding="utf-8", newline="") as input_file:
                reader = csv.reader(input_file)
                header = next(reader, None)
                if header is None:
                    raise ValueError(f"Empty source part: {part_path.name}")
                if expected_header is None:
                    expected_header = header
                    writer.writerow(header)
                elif header != expected_header:
                    raise ValueError(f"Header mismatch in {part_path.name}")
                for row in reader:
                    if len(row) != len(expected_header):
                        raise ValueError(
                            f"Invalid column count in {part_path.name}, row {row_count + 1}"
                        )
                    writer.writerow(row)
                    row_count += 1

    if row_count != expected_rows:
        destination.unlink(missing_ok=True)
        raise ValueError(f"Expected {expected_rows} records, reconstructed {row_count}")
    return row_count


def main() -> None:
    count = rebuild_source_csv(PARTS_DIR, OUTPUT_PATH)
    print(f"Rebuilt {count:,} records at {OUTPUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
