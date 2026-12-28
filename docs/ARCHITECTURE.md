# Architecture

React provides the farmer and administrator interface. FastAPI serves the production-built frontend on the same origin in the Docker demo. PostgreSQL stores accounts, price observations, recommendations, forecasts and administrative import audit events.

```mermaid
flowchart TD
  Web["Farmer and administrator browser"] --> API["React files and FastAPI routes"]
  Web -->|"District centre only"| Weather["Open-Meteo"]
  API --> DB["PostgreSQL"]
  API --> Crop["Crop Random Forest"]
  Bulletin["Kalimati daily bulletin"] --> Job["Scheduled GitHub Actions job"]
  Job --> Models["Next-day and seven-day price models"]
  Models --> Live["Published prices and forecasts (data/live)"]
  Live --> API
  Bulletin --> API
  Training["Offline crop training"] --> Crop
  CSV["Administrator CSV"] --> API
```

## Data model

```mermaid
erDiagram
  USERS o|--o{ CROP_RECOMMENDATIONS : owns
  USERS o|--o{ AUDIT_LOGS : performs
  MODEL_VERSIONS o|--o{ CROP_RECOMMENDATIONS : identifies
  MODEL_VERSIONS o|--o{ FORECAST_RUNS : identifies
  FORECAST_RUNS ||--o{ FORECAST_POINTS : contains
  USERS {
    int id PK
    string full_name
    string email UK
    string password_hash
    string role
    bool is_active
  }
  CROP_RECOMMENDATIONS {
    int id PK
    int user_id FK
    int model_version_id FK
    float nitrogen
    float phosphorus
    float potassium
    float temperature
    float humidity
    float ph
    float rainfall
    json recommendations
    datetime created_at
  }
  MODEL_VERSIONS {
    int id PK
    string model_type
    string version
    string dataset_hash
    json metrics
    string status
  }
  FORECAST_RUNS {
    int id PK
    int model_version_id FK
    string commodity
    string market
    date data_through_date
    int horizon_days
    datetime forecast_generated_at
  }
  FORECAST_POINTS {
    int id PK
    int forecast_run_id FK
    date forecast_date
    decimal predicted_price
    decimal lower_bound
    decimal upper_bound
  }
  PRICE_RECORDS {
    int id PK
    string commodity
    string grade
    string market
    date observed_on
    decimal minimum_price
    decimal maximum_price
    decimal average_price
    string source_name
  }
  AUDIT_LOGS {
    int id PK
    int user_id FK
    string action
    string resource_type
    json details
  }
  REVOKED_ACCESS_TOKENS {
    string digest PK
    datetime expires_at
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

The scheduled job reads the Kalimati bulletin, checks it, and rebuilds the next-day and seven-day forecasts when prices are new or corrected. It publishes the results to `data/live`. The API loads those files, so a page request never trains a model. The market page shows dated prices, the change since the previous market day, and each forecast beside the real price.

`GET /prices/{commodity}/forecast` is the older baseline that repeats the last price. A stale series needs an explicit historical flag there.

An administrator can also submit a CSV with source details. The whole file is checked before insertion, and a conflict stops the import. Successful uploads record the file checksum in the audit log.

## Boundaries

React holds the short-lived bearer token in memory. Argon2 hashes passwords. FastAPI checks account activity and role against PostgreSQL for protected requests. On sign-out, the API revokes the presented token and the browser discards it. Email verification and password recovery are not built. Models are trained and replaced with scripts, not from the website.


## UML use cases

```mermaid
flowchart TD
  Visitor["Visitor"] --> Browse(["Browse prices and forecasts"])
  Visitor --> Register(["Create account"])
  Farmer["Farmer"] --> Session(["Sign in or out"])
  Farmer --> Advice(["Request and revisit crop advice"])
  Farmer --> Weather(["Fill in district weather"])
  Farmer --> Soil(["Check soil workability"])
  Admin["Administrator"] --> Import(["Import verified prices"])
  Admin --> Evaluate(["View crop model evaluation"])
  Job["Bulletin scheduler"] --> Collect(["Collect bulletin and rebuild forecasts"])
```

## Data-flow diagrams

### Level 0

```mermaid
flowchart TD
  Farmer["Visitor or farmer"] -->|"Credentials, measurements, price request"| System(("MeroKrishi"))
  Admin["Administrator"] -->|"Verified CSV and source"| System
  Market["Kalimati market site"] -->|"Daily bulletin"| System
  Weather["Open-Meteo"] -->|"District weather"| System
  System -->|"Account, crop results, prices and forecasts"| Farmer
  System -->|"Import and evaluation results"| Admin
```

### Level 1

```mermaid
flowchart TD
  Input["Farmer or visitor"] --> Account("1 Account management")
  Input --> Advice("2 Crop recommendation")
  Input --> Prices("3 Market analysis")
  Admin["Administrator"] --> Import("4 Import prices")
  Market["Kalimati market site"] --> Collect("5 Collect bulletin and forecast")
  Collect --> Observations
  Collect --> Forecasts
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
