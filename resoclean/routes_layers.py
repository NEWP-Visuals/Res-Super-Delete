from fastapi import APIRouter, HTTPException
from typing import List
from .models import CompositionData, Layer, PreferencesRequest, CleanupRequest, CleanupResult
from .resolume_client import ResolumeClient
from .storage import Storage

router = APIRouter()
client = ResolumeClient()
storage = Storage()

@router.get("/api/composition") # Note: decorator fix in main usage
def get_composition():
    # Helper endpoint if needed, or just embed in layers
    return client.get_composition()

@router.get("/api/layers", response_model=CompositionData)
def get_layers(deck: str = "Default"):
    comp = client.get_composition()
    raw_layers = client.get_layers()
    
    # Load preferences
    prefs = storage.get_preferences(comp['id'], deck)
    
    # Enrich layers
    final_layers = []
    for l in raw_layers:
        # Check against preferences. Key is string in JSON.
        is_marked = prefs.get(str(l.id), False)
        l.marked_for_delete = is_marked
        final_layers.append(l)
        
    return CompositionData(
        composition_id=comp['id'],
        deck=deck,
        layers=final_layers
    )

@router.post("/api/preferences")
def save_preferences(request: PreferencesRequest):
    # Convert request list to format storage expects
    updates = [{'id': p.id, 'delete': p.delete} for p in request.layers]
    storage.save_preferences(request.composition_id, request.deck, updates)
    return {"status": "saved"}

@router.post("/api/cleanup", response_model=CleanupResult)
def run_cleanup(request: CleanupRequest):
    deleted = []
    failed = []
    
    ids_to_delete = []
    
    if request.layer_ids:
        ids_to_delete = request.layer_ids
    elif request.use_saved_preferences:
        # Load from storage
        prefs = storage.get_preferences(request.composition_id, request.deck)
        ids_to_delete = [int(lid) for lid, val in prefs.items() if val]
    
    for lid in ids_to_delete:
        success = client.delete_layer(lid)
        if success:
            deleted.append(lid)
        else:
            failed.append({"id": lid, "reason": "Failed to delete"})
            
    return CleanupResult(deleted=deleted, failed=failed)
