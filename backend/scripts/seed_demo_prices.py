"""Import the bundled, historical Kalimati price extract into the demo database."""

from pathlib import Path

from app.db.session import SessionLocal
from app.services.price_ingestion import import_price_csv

DATASET = Path(__file__).resolve().parents[2] / "data/raw/kalimati_prices_selected_2013_2021.csv"


def main() -> None:
    with SessionLocal() as db:
        result = import_price_csv(
            db,
            DATASET.read_bytes(),
            source_name="Kalimati historical extract (2013–2021)",
            source_url="https://opendatanepal.com/dataset/kalimati-tarkari-dataset",
        )
    print(f"Historical prices: {result.rows_inserted} imported, {result.rows_unchanged} unchanged")


if __name__ == "__main__":
    main()
