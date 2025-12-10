import requests
from typing import List, Optional, Dict, Any
from .config import RESOLUME_API_BASE, MOCK_MODE
from .models import Layer

class ResolumeClient:
    def __init__(self):
        self.base_url = RESOLUME_API_BASE
        self.mock_mode = MOCK_MODE

    def get_composition(self) -> Dict[str, Any]:
        if self.mock_mode:
            return {"id": "mock-comp-id-123", "name": "Mock Composition"}
        
        try:
            resp = requests.get(f"{self.base_url}/composition")
            resp.raise_for_status()
            data = resp.json()
            return {
                "id": str(data.get("id", "unknown")),
                "name": data.get("name", {}).get("value", "Unknown Composition")
            }
        except Exception as e:
            print(f"Error fetching composition: {e}")
            return {"id": "error", "name": "Connection Failed"}

    def get_layers(self) -> List[Layer]:
        if self.mock_mode:
            return [
                Layer(id=1, name="Template Layer 1", deck="Deck 1", index=1, color_id=1, marked_for_delete=False),
                Layer(id=2, name="Content Layer", deck="Deck 1", index=2, color_id=2, marked_for_delete=False),
                Layer(id=3, name="Overlay", deck="Deck 1", index=3, color_id=5, marked_for_delete=False),
                Layer(id=4, name="Template Layer 2", deck="Deck 2", index=4, color_id=0, marked_for_delete=False),
            ]

        layers = []
        index = 1
        print(f"DEBUG: Starting fetch loop from {self.base_url}")
        while True:
            try:
                # Per user request: /composition/layers/{index}
                url = f"{self.base_url}/composition/layers/{index}"
                print(f"DEBUG: Fetching {url}")
                resp = requests.get(url)
                
                print(f"DEBUG: Status {resp.status_code}")
                if resp.status_code == 404:
                    # End of layers
                    print("DEBUG: 404 reached, stopping.")
                    break
                
                if resp.status_code != 200:
                    print(f"Error fetching layer {index}: Status {resp.status_code}")
                    break

                l_data = resp.json()
                print(f"DEBUG: Data for layer {index}: {str(l_data)[:100]}...") # Log first 100 chars
                
                # Extract details based on user provided JSON
                l_id = l_data.get("id")
                # Name is a struct: "name": { "value": "..." }
                l_name = l_data.get("name", {}).get("value", f"Layer {index}")
                
                # Color is a struct: "colorid": { "value": "4", ... } - Value seems to be the ID string
                # We'll try to parse 'value' as int, or fallback to 'index'
                c_data = l_data.get("colorid", {})
                c_val = 0
                try:
                    c_val = int(c_data.get("value", 0))
                except ValueError:
                    c_val = 0

                layers.append(Layer(
                    id=l_id,
                    name=l_name,
                    # Deck concept might not be directly in layer property in this endpoint, 
                    # but we keep the field for compatibility.
                    deck="Global", 
                    index=index,
                    color_id=c_val,
                    marked_for_delete=False
                ))
                
                index += 1
            except Exception as e:
                print(f"Exception fetching layer {index}: {e}")
                break
                
        return layers

    def delete_layer(self, layer_id: int) -> bool:
        if self.mock_mode:
            print(f"[MOCK] Deleting layer {layer_id}")
            return True

        # In Resolume REST, deleting often requires a specific command or DELETE on the item URL
        # Assuming standard REST DELETE on the layer ID or Index if ID is unique
        try:
            # Note: We need to know if we delete by ID or Index. 
            # The previous implementation assumed ID. 
            # If Resolume requires index, we might need to map ID -> Index.
            # For now, sticking to ID as it's safer if supported.
            # If ID based delete isn't supported, we'd need to re-scan to find index.
            
            # Specific endpoint for deleting by ID as requested
            url = f"{self.base_url}/composition/layers/by-id/{layer_id}"
            print(f"DEBUG: Deleting layer {layer_id} via {url}")
            resp = requests.delete(url)
            
            if resp.status_code in [200, 204]:
                print(f"Successfully deleted layer {layer_id}")
                return True
            
            print(f"Failed to delete layer {layer_id}: Status {resp.status_code}")
            return False
        except Exception as e:
            print(f"Exception deleting layer {layer_id}: {e}")
            return False
