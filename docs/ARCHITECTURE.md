# Architecture

React provides the farmer and administrator interface. FastAPI serves the production-built frontend on the same origin in the Docker demo. PostgreSQL stores accounts, price observations, recommendations, forecasts and administrative import audit events.

```mermaid
flowchart TD
  Web["Farmer and administrator browser"] --> API["React assets and FastAPI routes"]
  API --> DB["PostgreSQL"]
  API --> Crop["Verified crop Random Forest artifact"]
  API --> Forecast["Kalimati persistence baseline"]
  Training["Offline crop training"] --> Crop
  Import["Kalimati CSV"] --> API
```

## Data model

```mermaid
erDiagram
  USERS o|--o{ CROP_RECOMMENDATIONS : owns
  USERS o|--o{ AUDIT_LOGS : performs
  MODEL_VERSIONS o|--o{ CROP_RECOMMENDATIONS : identifies
  MODEL_VERSIONS o|--o{ FORECAST_RUNS : identifies
  FORECAST_RUNS ||--o{ FORECAST_POINTS : contains
  REVOKED_ACCESS_TOKENS {
    string digest PK
    datetime expires_at
  }
  PRICE_RECORDS {
    int id PK
    string commodity
    string grade
    string market
    date observed_on
    decimal average_price
    string source_name
  }
```

The observation natural key combines commodity, grade, market and observation date. Forecast runs record the model version and latest observation date; forecast generation reads ordered observations for the selected commodity/grade/market. Full constraints and table definitions are in the [database guide](DATABASE.md) and [migration](../backend/migrations/versions/0001_initial_schema.py).

## Crop recommendation sequence

```mermaid
sequenceDiagram
  actor Farmer
  participant UI as React
  participant API as FastAPI
  participant DB as PostgreSQL
  Farmer->>UI: Enter seven measurements
  UI->>API: Submit measurements with bearer token
  API->>DB: Check active account
  API->>API: Validate model domain and rank crop classes
  API->>DB: Save recommendation and model reference
  API-->>UI: Return ranked crops and model version
```

## Price and import flow

The price view lists available database series and charts dated wholesale observations. Forecasting carries the latest observed average forward. Requests from stale series require an explicit historical demonstration flag and return the observation cutoff. An administrator submits a normalized CSV with source metadata. Validation runs before insertion and conflicts abort the full import. Successful uploads record the source checksum in the audit log.

## Boundaries

React holds the short-lived bearer token in memory. Argon2 hashes passwords. FastAPI checks account activity and role against PostgreSQL for protected requests. On sign-out, the API revokes the presented token and the browser discards it. Email verification, password recovery and the administrator model-promotion workflow remain pending.


## UML use cases

```mermaid
flowchart TD
  Visitor["Visitor"] --> Browse(["Browse prices and forecasts"])
  Visitor --> Register(["Create account"])
  Farmer["Farmer"] --> Session(["Sign in or out"])
  Farmer --> Advice(["Request and revisit crop advice"])
  Admin["Administrator"] --> Import(["Import verified prices"])
  Admin --> Evaluate(["View crop model evaluation"])
```

## Data-flow diagrams

### Level 0

```mermaid
flowchart TD
  Farmer["Visitor or farmer"] -->|"Credentials, measurements, price request"| System(("MeroKrishi"))
  Admin["Administrator"] -->|"Verified CSV and source"| System
  System -->|"Account, crop results, price data"| Farmer
  System -->|"Import and evaluation results"| Admin
```

### Level 1

```mermaid
flowchart TD
  Input["Farmer or visitor"] --> Account("1 Account management")
  Input --> Advice("2 Crop recommendation")
  Input --> Prices("3 Market analysis")
  Admin["Administrator"] --> Import("4 Import prices")
  Account --> Accounts[("Accounts and revoked tokens")]
  Advice --> History[("Recommendation history")]
  Prices --> Observations[("Price observations")]
  Prices --> Forecasts[("Forecast runs and points")]
  Import --> Observations
  Import --> Audit[("Import audit events")]
```

### Level 2 · Price import

```mermaid
flowchart TD
  Admin["Administrator"] --> Guard("4.1 Verify role")
  Guard --> Parse("4.2 Validate CSV structure and values")
  Parse --> Compare("4.3 Check observation keys")
  Observations[("Price observations")] --> Compare
  Compare -->|"Valid or identical rows"| Commit("4.4 Commit new observations")
  Compare -->|"Conflicting observation"| Reject["Return validation error"]
  Parse -->|"Invalid row"| Reject
  Commit --> Observations
  Commit --> Audit[("Import audit events")]
  Commit --> Result["Return counts and checksum"]
```

## UML class diagram

```mermaid
classDiagram
  class User {
    int id
    str email
    str role
  }
  class CropRecommendation {
    list recommendations
    datetime created_at
  }
  class ModelVersion {
    str version
    str dataset_hash
    dict metrics
  }
  class ForecastRun {
    date data_through_date
    int horizon_days
  }
  class ForecastPoint {
    date forecast_date
    decimal predicted_price
  }
  User "0..1" -- "0..*" CropRecommendation
  ModelVersion "0..1" -- "0..*" CropRecommendation
  ModelVersion "0..1" -- "0..*" ForecastRun
  ForecastRun "1" *-- "0..*" ForecastPoint
```
