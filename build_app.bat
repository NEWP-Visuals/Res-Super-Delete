pyinstaller --noconfirm ^
    --onefile ^
    --windowed ^
    --name "ResolumeLayerCleanup" ^
    --add-data "resoclean/frontend;resoclean/frontend" ^
    --hidden-import "uvicorn.logging" ^
    --hidden-import "uvicorn.loops" ^
    --hidden-import "uvicorn.loops.auto" ^
    --hidden-import "uvicorn.protocols" ^
    --hidden-import "uvicorn.protocols.http" ^
    --hidden-import "uvicorn.protocols.http.auto" ^
    --hidden-import "uvicorn.lifespan" ^
    --hidden-import "uvicorn.lifespan.on" ^
    --icon "icon.ico" ^
    desktop_app.py
