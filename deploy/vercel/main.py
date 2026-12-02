from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse, RedirectResponse

from app.main import app

PUBLIC = (Path(__file__).parent / "public").resolve()


# Same-origin Flutter web: serve the build and fall back to index.html for client routes.
# Registered after the /api/v1 routers, so API routes always win.
@app.get("/{path:path}", include_in_schema=False)
def web(path: str):
    if path.startswith("api/"):
        raise HTTPException(404)
    target = (PUBLIC / path).resolve()
    if target.is_file() and PUBLIC in target.parents:
        return FileResponse(target)
    # Vercel serves public/ from its CDN, so the function has no index.html; the app uses hash routes.
    if path:
        return RedirectResponse("/")
    return FileResponse(PUBLIC / "index.html", headers={"Cache-Control": "no-cache"})
