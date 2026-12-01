from pathlib import Path

from scripts.merge_kalimati_parts import rebuild_source_csv

ROOT = Path(__file__).resolve().parents[2]


def test_full_kalimati_source_archive_rebuilds_all_records(tmp_path: Path) -> None:
    output = tmp_path / "kalimati_full.csv"

    count = rebuild_source_csv(
        ROOT / "data/raw/kalimati_source_parts",
        output,
    )

    assert count == 197161
    assert output.is_file()
    with output.open(encoding="utf-8") as file:
        assert next(file).strip() == "SN,Commodity,Date,Unit,Minimum,Maximum,Average"
        assert sum(1 for _ in file) == 197161
