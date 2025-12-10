from pydantic import BaseModel
from typing import List, Optional

class Layer(BaseModel):
    id: int
    name: str
    deck: Optional[str] = None
    index: int
    color_id: Optional[int] = None
    marked_for_delete: bool = False

class CompositionData(BaseModel):
    composition_id: str
    deck: str
    layers: List[Layer]

class LayerPreference(BaseModel):
    id: int
    delete: bool

class PreferencesRequest(BaseModel):
    composition_id: str
    deck: str
    layers: List[LayerPreference]

class CleanupRequest(BaseModel):
    composition_id: str
    deck: str
    layer_ids: Optional[List[int]] = None
    use_saved_preferences: bool = False

class CleanupResult(BaseModel):
    deleted: List[int]
    failed: List[dict]
