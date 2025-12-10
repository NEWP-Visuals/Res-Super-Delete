import webbrowser
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .config import APP_HOST, APP_PORT, STATIC_DIR
from .routes_layers import router as layers_router
import uvicorn
import os

app = FastAPI(title="Resolume Layer Cleanup")

# Include Routers
app.include_router(layers_router)

# Mount Static Files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.on_event("startup")
async def startup_event():
    url = f"http://{APP_HOST}:{APP_PORT}"
    print(f"Server starting at {url}")
    # webbrowser.open(url) # Uncomment to auto-open in real usage

if __name__ == "__main__":
    # In development/agent usage, we might run this manually or via tool.
    # For standalone usage:
    uvicorn.run(app, host=APP_HOST, port=APP_PORT)
