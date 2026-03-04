from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import RedirectResponse, HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import RedirectResponse
from .settings import Settings
from . import db, base62
from .models import CreateLinkRequest, CreateLinkResponse

settings = Settings()
app = FastAPI(title="PrivLink", version="0.1.0")

from fastapi.responses import JSONResponse

NOT_FOUND_HTML = """
<!doctype html>
<html>
  <head><meta charset="utf-8"><title>PrivLink - Not Found</title></head>
  <body style="font-family: sans-serif; padding: 2rem;">
    <h2>Link not found</h2>
    <p>This short link doesn’t exist or was disabled.</p>
  </body>
</html>
"""

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    is_api = (
        request.url.path.startswith("/api")
        or request.url.path.startswith("/docs")
        or request.url.path.startswith("/openapi.json")
    )

    if is_api:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    if exc.status_code == 404:
        return HTMLResponse(content=NOT_FOUND_HTML, status_code=404)

    return HTMLResponse(content="An error occurred.", status_code=exc.status_code)

def require_admin(authorization: str | None) -> None:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    if token != settings.admin_token:
        raise HTTPException(status_code=403, detail="Invalid token")

@app.on_event("startup")
def startup():
    db.init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/links", response_model=CreateLinkResponse)
def create_link(payload: CreateLinkRequest, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    link_id = db.insert_link(str(payload.long_url))
    code = base62.encode(link_id)
    short_url = f"{settings.base_url.rstrip('/')}/{code}"
    return CreateLinkResponse(code=code, short_url=short_url, long_url=str(payload.long_url))

@app.get("/{code}")
def redirect(code: str):
    try:
        link_id = base62.decode(code)
    except ValueError:
        raise HTTPException(status_code=404, detail="Unknown code")

    # SQLite INTEGER is signed 64-bit. If link_id is larger, treat as invalid.
    if link_id > 9_223_372_036_854_775_807:
        raise HTTPException(status_code=404, detail="Unknown code")

    row = db.get_link_by_id(link_id)
    if not row or int(row["is_disabled"]) == 1:
        raise HTTPException(status_code=404, detail="Unknown code")

    db.increment_clicks(link_id)
    return RedirectResponse(url=row["long_url"], status_code=302)

@app.delete("/api/links/{code}")
def delete_link(code: str, authorization: str | None = Header(default=None)):
    require_admin(authorization)
    try:
        link_id = base62.decode(code)
    except ValueError:
        raise HTTPException(status_code=404, detail="Unknown code")

    ok = db.disable_link(link_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Unknown code")
    return {"status": "disabled", "code": code}
