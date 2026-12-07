"""Collect the dated per-kilogram wholesale bulletin from Kalimati."""
import asyncio
import csv
import io
import logging
import re
from urllib.request import Request, urlopen

import nepali_datetime
from bs4 import BeautifulSoup

from app.db.session import SessionLocal
from app.services.price_ingestion import import_price_csv

URL = "https://kalimatimarket.gov.np/price"
MONTH_NAMES = (
    ("बैशाख", "वैशाख"), ("जेठ", "ज्येष्ठ"), ("असार", "आषाढ"),
    ("साउन", "श्रावण"), ("भदौ", "भाद्र"), ("असोज", "आश्विन"),
    ("कात्तिक", "कार्तिक"), ("मङ्सिर", "मंसिर"), ("पुस", "पौष"),
    ("माघ",), ("फागुन", "फाल्गुन"), ("चैत", "चैत्र"),
)
MONTHS = {name: month for month, names in enumerate(MONTH_NAMES, 1) for name in names}
DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
# Bulletin names of the bundled 2013-2021 series, so live rows extend that history.
HISTORY_NAMES = {
    "गोलभेडा ठूलो(नेपाली)": "Tomato Big(Nepali)",
    "प्याज सुकेको (भारतीय)": "Onion Dry (Indian)",
    "गाजर(लोकल)": "Carrot(Local)",
    "बन्दा(लोकल)": "Cabbage(Local)",
}


def parse_bulletin(html: str) -> bytes:
    page = BeautifulSoup(html, "html.parser")
    for heading in page.select("h2,h3,h4,h5"):
        label = heading.get_text(" ", strip=True).translate(DIGITS)
        match = re.search(r"वि\.?\s*सं\.?\s*(\S+)\s+(\d{1,2}),?\s+(\d{4})", label)
        if "थोक" in label and match:
            break
    else:
        raise ValueError("Missing dated wholesale bulletin")
    month, day, year = match.groups()
    published = nepali_datetime.date(int(year), MONTHS[month], int(day)).to_datetime_date()
    table = heading.find_next("table")
    if table is None:
        raise ValueError("Missing wholesale price table")
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["commodity", "date", "unit", "minimum_npr", "maximum_npr", "average_npr"])
    imported = 0
    for row in table.select("tr"):
        cells = [cell.get_text(" ", strip=True).translate(DIGITS) for cell in row.select("td")]
        if len(cells) != 5 or re.sub(r"[.\s\u200c\u200d]", "", cells[1]) != "केजी":
            continue
        prices = [re.sub(r"^र[ूु]\.?\s*", "", value).replace(",", "") for value in cells[2:]]
        writer.writerow([HISTORY_NAMES.get(cells[0], cells[0]), published, "kg", *prices])
        imported += 1
    if not imported:
        raise ValueError("No per-kilogram observations in bulletin")
    return buffer.getvalue().encode()


def sync_once():
    request = Request(URL, headers={"User-Agent": "MeroKrishi daily market reader"})
    with urlopen(request, timeout=15) as response:
        document = response.read(2_000_001)
    if len(document) > 2_000_000:
        raise ValueError("Bulletin is unexpectedly large")
    content = parse_bulletin(document.decode("utf-8"))
    with SessionLocal() as db:
        return import_price_csv(
            db, content, source_name="Kalimati Market Committee", source_url=URL, revise_same_source=True
        )


async def sync_loop():
    while True:
        try:
            await asyncio.to_thread(sync_once)
        except Exception:
            logging.getLogger(__name__).exception("Kalimati price update failed")
        await asyncio.sleep(1800)
