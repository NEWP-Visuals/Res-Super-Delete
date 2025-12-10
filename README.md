# Resolume Layer Cleanup Tool

A simple tool to manage and delete "template layers" in Resolume compositions via the REST API.

## Quick Start

1. **Install Python 3.10+**: Ensure Python is installed and added to your PATH.
2. **Install Dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

3. **Configure Resolume**:
    * Open Resolume preferences.
    * Enable the Web Server / REST API on port `8080`.
    * *Note: If testing without Resolume, the tool defaults to Mock Mode.*

4. **Run the Tool**:

    ```bash
    python -m resoclean.main
    ```

    * The web interface should automatically open in your browser at `http://127.0.0.1:8123`.

### Easy Launch

* **Windows**: Double-click `run_cleanup_tool.bat`.
* **macOS**: Double-click `run_cleanup_tool.command` (you may need to run `chmod +x run_cleanup_tool.command` first).

## User Guide

### 1. The Interface

The web page shows a list of all layers in the current composition (or Mock composition).

* **Columns**: Checkbox, Index, Name, Deck, Status.
* **Status "Marked"**: Indicates the layer is saved in your preferences for deletion.

### 2. Marking Layers

* Check the boxes for layers you want to remove (e.g., empty template layers).

* Ensure the tool is running (`python -m resoclean.main`).
* Check the console output for errors.

### "Connection Failed" / Layers not loading

* **Is Resolume running?**
* **Is the Web Server enabled?** Check Resolume Preferences > System > Web Server.
* **Wrong Port?** Edit `resoclean/config.py` if your Resolume port is not 8080.

### Tool opens in "Mock Mode"

* By default, `MOCK_MODE` is set to `True` in `resoclean/config.py` for safety.
* To use with real Resolume:
    1. Open `resoclean/config.py`.
    2. Change `MOCK_MODE = True` to `MOCK_MODE = False`.
    3. Restart the tool.
