import os

# Resolume Connection
RESOLUME_HOST = os.getenv("RESOLUME_HOST", "127.0.0.1")
RESOLUME_PORT = int(os.getenv("RESOLUME_PORT", "8080"))
RESOLUME_API_BASE = f"http://{RESOLUME_HOST}:{RESOLUME_PORT}/api/v1"

# App Settings
APP_HOST = "127.0.0.1"
APP_PORT = 8123
MOCK_MODE = os.getenv("MOCK_MODE", "False").lower() == "true"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_FILE = os.path.join(BASE_DIR, "layer_cleanup_prefs.json")
STATIC_DIR = os.path.join(BASE_DIR, "frontend")
