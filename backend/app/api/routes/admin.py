"""Small protected route proving administrator authorization."""

from fastapi import APIRouter, Depends

from app.api.deps import require_roles

router = APIRouter(prefix="/admin", tags=["administration"])


@router.get("/access-check", dependencies=[Depends(require_roles("admin"))])
def administrator_access_check() -> dict[str, str]:
    """Return success only to authenticated administrator accounts."""
    return {"status": "ok", "access": "admin"}
