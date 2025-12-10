import uvicorn
import webview
import threading
import sys
import os
import time
from resoclean.main import app

def start_server():
    # Run Uvicorn programmatically
    # port=0 means random free port, but we want to stick to 8123 or dynamic if needed.
    # Sticking to 8123 for now to match current logic, but ideally we'd find a free port.
    uvicorn.run(app, host="127.0.0.1", port=8123, log_level="error")

def main():
    # Start the server in a separate thread
    t = threading.Thread(target=start_server)
    t.daemon = True
    t.start()

    # Give it a moment to ensure server starts (simple approach)
    time.sleep(1)

    # Create the window
    webview.create_window(
        'Resolume Layer Cleanup', 
        'http://127.0.0.1:8123',
        width=850,
        height=700,
        resizable=True
    )

    # Start the GUI loop
    webview.start()

if __name__ == '__main__':
    main()
