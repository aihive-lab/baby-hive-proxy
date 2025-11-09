import os, requests
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse

TARGET = os.getenv("TARGET_BASE", "").rstrip("/")
app = FastAPI(title="Render Proxy for Baby Hive")

@app.get("/")
def health():
    return {"proxy": "alive", "target": TARGET or "UNSET"}

@app.api_route("/{path:path}", methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(path: str, request: Request):
    if not TARGET:
        return PlainTextResponse("TARGET_BASE not set", status_code=500)
    method = request.method
    headers = {k:v for k,v in request.headers.items() if k.lower() != "host"}
    body = await request.body()
    resp = requests.request(method, f"{TARGET}/{path}", headers=headers, data=body)
    try:
        return JSONResponse(status_code=resp.status_code, content=resp.json())
    except Exception:
        return PlainTextResponse(resp.text, status_code=resp.status_code)
