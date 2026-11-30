"""FastAPI application entry point for the agricultural decision-support API.""" 

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AgroSathi API",
    description="Crop recommendation and vegetable price forecasting for Nepali farmers.",
    version="0.1.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
)

# Restrict origins through configuration before deploying publicly.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

api = FastAPI()

@api.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Return a lightweight liveness response."""
    return {"status": "ok", "service": "agrosathi-api", "version": app.version}

app.mount("/api/v1", api)
