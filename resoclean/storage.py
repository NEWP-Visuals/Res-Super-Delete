import json
import os
from typing import Dict, Any, List
from .config import STORAGE_FILE

class Storage:
    def __init__(self):
        self.file_path = STORAGE_FILE
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump({}, f)

    def _load(self) -> Dict[str, Any]:
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def _save(self, data: Dict[str, Any]):
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=2)

    def get_preferences(self, composition_id: str, deck: str) -> Dict[str, bool]:
        data = self._load()
        key = f"{composition_id}::{deck}"
        return data.get(key, {})

    def save_preferences(self, composition_id: str, deck: str, layer_updates: List[Dict[str, Any]]):
        """
        layer_updates: List of dicts with 'id' (int) and 'delete' (bool)
        """
        data = self._load()
        key = f"{composition_id}::{deck}"
        
        if key not in data:
            data[key] = {}
            
        for item in layer_updates:
            l_id = str(item['id']) # Store keys as strings in JSON
            data[key][l_id] = item['delete']
            
        self._save(data)
