document.addEventListener('DOMContentLoaded', () => {
    const layersBody = document.getElementById('layers-body');
    const compInfo = document.getElementById('comp-info');
    const btnCleanup = document.getElementById('btn-cleanup');
    const statusMsg = document.getElementById('status-msg');
    const selectAll = document.getElementById('select-all');

    const loadingIndicator = document.getElementById('loading-indicator');
    const layersTable = document.getElementById('layers-table');
    const errorContainer = document.getElementById('error-container');
    const errorText = document.getElementById('error-text');

    let currentCompId = null;
    let currentDeck = "Default";
    let currentLayers = [];

    const btnRetry = document.getElementById('btn-retry');
    const btnRefresh = document.getElementById('btn-refresh');

    // Retry Handler
    if (btnRetry) btnRetry.addEventListener('click', fetchLayers);

    // Refresh Handler
    if (btnRefresh) btnRefresh.addEventListener('click', fetchLayers);

    // Helper to show status
    function showStatus(msg, type = 'success') {
        statusMsg.textContent = msg;
        statusMsg.className = 'status-message';
        statusMsg.classList.add(type === 'error' ? 'status-error' : 'status-success');
        statusMsg.style.display = 'block';
        setTimeout(() => {
            statusMsg.className = 'status-message';
            statusMsg.style.display = 'none';
        }, 5000);
    }

    // Load kept layers from localStorage
    const getKeptLayers = () => {
        try {
            const stored = localStorage.getItem('keptLayers');
            return stored ? JSON.parse(stored) : [];
        } catch (e) {
            console.error("Error reading localStorage", e);
            return [];
        }
    };

    // Save kept layer ID
    const toggleKeptLayer = (id, isKept) => {
        let kept = getKeptLayers();
        if (isKept) {
            if (!kept.includes(id)) kept.push(id);
        } else {
            kept = kept.filter(k => k !== id);
        }
        localStorage.setItem('keptLayers', JSON.stringify(kept));
    };

    // Fetch layers
    async function fetchLayers() {
        // Reset UI State
        if (loadingIndicator) loadingIndicator.style.display = 'block';
        if (layersTable) layersTable.style.display = 'none';
        if (errorContainer) errorContainer.style.display = 'none';
        if (btnCleanup) btnCleanup.style.display = 'none';

        try {
            const res = await fetch('/api/layers');
            if (!res.ok) throw new Error(`Server returned ${res.status}: ${res.statusText}`);

            const data = await res.json();

            currentCompId = data.composition_id;
            currentDeck = data.deck;
            currentLayers = data.layers.reverse(); // Inverse order

            if (currentLayers.length === 0) {
                showError("Connected to Resolume, but no layers were found in the current composition.");
                return;
            }

            renderLayers();

            // Success State
            if (loadingIndicator) loadingIndicator.style.display = 'none';
            if (layersTable) layersTable.style.display = 'table';
            if (btnCleanup) btnCleanup.style.display = 'inline-block';

        } catch (err) {
            console.error(err);
            // Enhanced error message
            let niceMsg = err.message;
            if (niceMsg && niceMsg.includes("Failed to fetch")) {
                niceMsg = "Could not connect to the Cleanup Tool Backend.";
            }
            showError(niceMsg);
        }
    }

    function showError(msg) {
        if (loadingIndicator) loadingIndicator.style.display = 'none';
        if (layersTable) layersTable.style.display = 'none';
        if (errorContainer) errorContainer.style.display = 'block';
        if (btnCleanup) btnCleanup.style.display = 'none';
        if (errorText) errorText.textContent = msg;
    }

    // Render table
    function renderLayers() {
        layersBody.innerHTML = '';
        const keptLayers = getKeptLayers();

        currentLayers.forEach(layer => {
            const tr = document.createElement('tr');
            tr.classList.add('layer-row');

            // Apply Resolume Color Class
            const cid = layer.color_id !== undefined ? layer.color_id : 0;
            tr.classList.add(`reso-color-${cid}`);

            const tdCheck = document.createElement('td');
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';

            // LOGIC INVERSION: Checked = Keep
            checkbox.checked = keptLayers.includes(layer.id);

            checkbox.dataset.id = layer.id;
            checkbox.dataset.name = layer.name;

            // Persistence
            checkbox.addEventListener('change', (e) => {
                toggleKeptLayer(layer.id, e.target.checked);
                updateRowStatus(tr, e.target.checked);
            });

            tdCheck.appendChild(checkbox);

            const tdIndex = document.createElement('td');
            tdIndex.textContent = layer.index;

            const tdName = document.createElement('td');
            // Auto-replace # with Index
            let displayName = layer.name;
            if (displayName && displayName.includes('#')) {
                displayName = displayName.replace('#', layer.index);
            }
            tdName.textContent = displayName;

            const tdDeck = document.createElement('td');
            tdDeck.textContent = layer.deck || '-';

            const tdStatus = document.createElement('td');
            updateStatusCell(tdStatus, checkbox.checked);

            tr.appendChild(tdCheck);
            tr.appendChild(tdIndex);
            tr.appendChild(tdName);
            tr.appendChild(tdDeck);
            tr.appendChild(tdStatus);
            layersBody.appendChild(tr);
        });
    }

    function updateRowStatus(row, isKept) {
        const statusCell = row.cells[4];
        if (statusCell) {
            updateStatusCell(statusCell, isKept);
        }
    }

    function updateStatusCell(cell, isKept) {
        cell.textContent = isKept ? 'Kept' : 'Delete';
        cell.className = '';
        cell.classList.add(isKept ? 'status-kept' : 'status-delete');
    }

    // Select All (Keep All)
    if (selectAll) {
        selectAll.addEventListener('change', (e) => {
            const checkboxes = layersBody.querySelectorAll('input[type="checkbox"]');
            checkboxes.forEach(cb => {
                cb.checked = e.target.checked;
                toggleKeptLayer(parseInt(cb.dataset.id), cb.checked);
                updateRowStatus(cb.closest('tr'), cb.checked);
            });
        });
    }

    // Run Cleanup
    if (btnCleanup) {
        btnCleanup.addEventListener('click', async (e) => {
            e.preventDefault();
            console.log("DEBUG: Run Cleanup Clicked");

            // Collect UNCHECKED layers (to delete)
            const checkboxes = layersBody.querySelectorAll('input[type="checkbox"]');
            const idsToDelete = [];
            const namesToDelete = [];

            checkboxes.forEach(cb => {
                if (!cb.checked) {
                    idsToDelete.push(parseInt(cb.dataset.id));
                    namesToDelete.push(cb.dataset.name);
                }
            });

            if (idsToDelete.length === 0) {
                showStatus('All layers are kept. Nothing to delete.', 'success');
                return;
            }

            // Confirmation with names
            const confirmMsg = `You are about to delete ${idsToDelete.length} layers:\n\n- ${namesToDelete.join('\n- ')}\n\nAre you sure you want to proceed?`;

            if (!confirm(confirmMsg)) return;

            try {
                const res = await fetch('/api/cleanup', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        composition_id: currentCompId,
                        deck: currentDeck,
                        layer_ids: idsToDelete,
                        use_saved_preferences: false
                    })
                });

                const result = await res.json();

                if (result.deleted && result.deleted.length > 0) {
                    showStatus(`Deleted ${result.deleted.length} layers. Reloading...`);
                    setTimeout(fetchLayers, 1500);
                } else {
                    showStatus('No layers were deleted (or server error).', 'error');
                }
            } catch (err) {
                showStatus(err.message, 'error');
            }
        });
    }

    // Initial load
    fetchLayers();
});
