# Kalimati price data import guide

This guide describes the normalized CSV contract accepted by the MeroKrishi backend. It does not certify that a dataset is current, complete, accurate or licensed for redistribution.

## 1. Prepare and verify the source

Before importing a file:

1. Confirm the publisher and the dataset-specific license.
2. Record the source URL, retrieval date and geographic market.
3. Confirm prices are wholesale observations and are expressed per kilogram.
4. Preserve the original source file separately; do not edit it to fit the import schema.
5. Normalize a working copy and review its row counts, missing values, duplicate keys and date range.

The existing committed Kalimati selected dataset is historical and ends on 2021-05-13. Do not use it to represent today's prices. The forecast endpoint will refuse to forecast when the latest observation is more than 30 days old.

## 2. CSV schema

Use UTF-8 CSV with this header:

```csv
commodity,date,unit,minimum_npr,maximum_npr,average_npr,grade,source_record_id
```

| Column | Required | Rule |
|---|---|---|
| commodity | Yes | 1–120 characters; preserve the source label |
| date | Yes | ISO date, `YYYY-MM-DD` |
| unit | Yes | `kg`, `kilogram` or `kilograms` only |
| minimum_npr | Yes | Finite, non-negative decimal |
| maximum_npr | Yes | Finite, non-negative decimal |
| average_npr | Yes | Finite decimal between minimum and maximum |
| grade | No | Up to 80 characters; blank when source has no grade |
| source_record_id | No | Source row identifier; deterministic key is generated if blank |

The importer stores unit `NPR/kg`. It does not convert per-dozen, per-quintal, per-piece or other units. Convert only when the source provides a defensible conversion rule, and document that rule outside the import.

## 3. Import as an administrator

Authenticate using an administrator account and upload the CSV as multipart form data:

```bash
curl -X POST "http://localhost:8000/api/v1/admin/prices/upload" \
  -H "Authorization: Bearer $MEROKRISHI_ADMIN_TOKEN" \
  -F "file=@market_prices.csv;type=text/csv" \
  -F "source_name=Kalimati verified daily prices" \
  -F "source_url=https://example.org/dataset"
```

Replace the example source URL with the actual publisher URL. Do not use the example URL as a real source.

Limits: 10 MiB and 50,000 data rows per request. The complete upload is validated before insertion. Any malformed row rejects the full file. Identical observations already in the database are skipped. A different price for an existing commodity/grade/market/date key rejects the full import; the endpoint never overwrites that observation. Successful imports return the SHA-256 checksum and create an administrator audit event.

## 4. Verify imported data

- `GET /api/v1/prices/vegetables` lists available commodity/grade combinations and their observed date ranges.
- `GET /api/v1/prices/{commodity}/history` returns stored observations in reverse chronological order.
- Check the returned `data_through_date` and source name before using values in a report.
- Compare imported row counts and checksums with the original source and the import response.

## 5. Forecast behavior

`GET /api/v1/prices/{commodity}/forecast?horizon=7` requires at least 30 observations and a latest observation no older than 30 days. It currently uses a persistence baseline (the latest observed average price), not a fitted Random Forest. Each forecast run and its forecast points are stored with a dataset checksum and model-version record.

A seven-day response is not evidence that seven-day accuracy has been validated. The project still needs a rolling-origin seven-day backtest and recent verified market data before forecasts can be presented as decision-grade guidance.
