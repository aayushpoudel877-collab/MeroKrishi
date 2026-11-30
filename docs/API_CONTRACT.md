# API Contract (planned)

Base path: `/api/v1`. JSON responses use consistent error messages. This document is a contract to implement and test, not a claim that every endpoint exists yet.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Service status and version |
| POST | `/crop/recommend` | Validate inputs and return up to 3 crop suggestions |
| GET | `/prices/vegetables` | List supported vegetables |
| GET | `/prices/{vegetable}/history` | Historical observations |
| GET | `/prices/{vegetable}/forecast` | Forecast next 7 days |
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Authenticate and issue token |
| GET | `/history/recommendations` | Current user's history |
| POST | `/admin/prices/upload` | Validate/import price CSV (admin only) |
| POST | `/admin/models/retrain` | Train/evaluate candidate model (admin only) |
| GET | `/admin/models` | Model versions and metrics (admin only) |

## Crop request example

```json
{
  "nitrogen": 90,
  "phosphorus": 42,
  "potassium": 43,
  "temperature": 25.5,
  "humidity": 80,
  "ph": 6.5,
  "rainfall": 200
}
```

Response should include a list of crop names and scores, model version, and a user-facing caveat.

## Price forecast response

Each forecast point should include ISO date, predicted price in NPR/kg, vegetable identifier, horizon and model version. If history is insufficient, return a clear validation/service error rather than fabricating values.
