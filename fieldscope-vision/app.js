const Config = {
    API_BASE: 'http://127.0.0.1:8000/api',
    MAP_TILES: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    MAP_ATTRIBUTION: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
};

const State = {
    activeTab: 'dashboard',
    features: [],
    uploads: [],
    duplicates: [],
    layers: [
        { id: 'coverage', name: 'Coverage Areas', visible: true, color: '#14b8a6', type: 'coverage' },
        { id: 'heatmap', name: 'Density Heatmap', visible: false, color: '#f59e0b', type: 'heatmap' },
        { id: 'duplicates', name: 'Duplicate Overlaps', visible: true, color: '#ef4444', type: 'duplicates' }
    ],
    filters: {
        participant: null,
        project: null,
        region: null,
        dateFrom: null,
        dateTo: null
    },
    maps: new Map(),
    mapLayerGroups: new Map(),
    stats: {
        projectBreakdown: [],
        coordinatorBreakdown: []
    }
};

const ApiService = {
    async fetchStats() {
        try {
            const response = await fetch(`${Config.API_BASE}/stats/`);
            return response.ok ? response.json() : null;
        } catch (e) {
            console.error('Stats fetch failed:', e);
            return null;
        }
    },

    async fetchFeatures() {
        const response = await fetch(`${Config.API_BASE}/features/geojson/`);
        const data = await response.json();
        return data.features.map(f => ({
            id: f.properties.id,
            name: f.properties.name,
            type: f.geometry.type,
            coordinates: f.geometry.coordinates,
            properties: f.properties,
            uploadedBy: f.properties.uploaded_by,
            uploadedAt: new Date(f.properties.upload_date),
            project: f.properties.project,
            region: 'Unknown'
        }));
    },

    async fetchDuplicates() {
        const response = await fetch(`${Config.API_BASE}/duplicates/`);
        const data = await response.json();
        return data.map(d => ({
            id: d.id,
            originalFeatureId: d.existing_area,
            duplicateFeatureId: d.new_area,
            overlapPercentage: d.overlap_percentage,
            status: d.status,
            detectedAt: new Date(d.detected_at)
        }));
    },

    async fetchUploads() {
        const response = await fetch(`${Config.API_BASE}/uploads/`);
        const data = await response.json();
        return data.map(u => ({
            id: u.id,
            filename: u.file_name || `Upload ${u.id}`,
            uploadedBy: u.uploaded_by_name,
            uploadedAt: new Date(u.uploaded_at),
            project: u.project_name,
            region: u.region,
            status: u.status,
            duplicatesFound: 0
        }));
    },

    async uploadFile(formData) {
        const response = await fetch(`${Config.API_BASE}/uploads/`, {
            method: 'POST',
            body: formData
        });
        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.detail || `Upload failed (${response.status})`);
        }
        return response.json();
    },

    async updateDuplicateStatus(id, status) {
        const response = await fetch(`${Config.API_BASE}/duplicates/${id}/`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status })
        });
        return response.ok;
    }
};

const MapManager = {
    getOrInit(mapId) {
        if (!State.maps.has(mapId)) {
            const map = L.map(mapId).setView([0, 0], 2);
            L.tileLayer(Config.MAP_TILES, {
                attribution: Config.MAP_ATTRIBUTION
            }).addTo(map);

            const layerGroup = L.layerGroup().addTo(map);
            State.maps.set(mapId, map);
            State.mapLayerGroups.set(mapId, layerGroup);
        }
        return { map: State.maps.get(mapId), layerGroup: State.mapLayerGroups.get(mapId) };
    },

    update(mapId, features) {
        const { map, layerGroup } = this.getOrInit(mapId);
        layerGroup.clearLayers();

        if (features.length === 0) return;

        // Render GeoJSON Layer
        const coverageLayer = State.layers.find(l => l.type === 'coverage');
        if (coverageLayer && coverageLayer.visible) {
            this.renderGeoJSONLayer(layerGroup, features, coverageLayer.color);
        }

        // Render Heatmap Layer
        const heatmapLayer = State.layers.find(l => l.type === 'heatmap');
        if (heatmapLayer && heatmapLayer.visible) {
            this.renderHeatmapLayer(map, layerGroup, features);
        }

        // Render Duplicates Layer
        const duplicatesLayer = State.layers.find(l => l.type === 'duplicates');
        if (duplicatesLayer && duplicatesLayer.visible && State.activeTab === 'duplicates') {
            this.renderDuplicatesLayer(layerGroup);
        }

        this.fitBounds(map, layerGroup);
    },

    renderGeoJSONLayer(layerGroup, features, color) {
        L.geoJSON(features.map(f => ({
            type: "Feature",
            geometry: { type: f.type, coordinates: f.coordinates },
            properties: f
        })), {
            style: { color: color, fillColor: color, fillOpacity: 0.3, weight: 2 },
            pointToLayer: (f, latlng) => L.marker(latlng),
            onEachFeature: (f, layer) => {
                layer.bindPopup(`
                    <div class="p-2">
                        <strong class="d-block mb-1">${f.properties.name}</strong>
                        <div class="small text-muted">Project: ${f.properties.project}</div>
                        <div class="small text-muted">Uploaded by: ${f.properties.uploadedBy}</div>
                    </div>
                `);
            }
        }).addTo(layerGroup);
    },

    renderHeatmapLayer(map, layerGroup, features) {
        const heatPoints = [];
        features.forEach(f => {
            if (f.type === 'Point') {
                heatPoints.push([f.coordinates[1], f.coordinates[0], 1]);
            } else {
                const coords = f.type === 'Polygon' ? f.coordinates[0] : f.coordinates[0][0];
                if (coords && coords.length > 0) {
                    let lat = 0, lng = 0;
                    coords.forEach(c => { lat += c[1]; lng += c[0]; });
                    heatPoints.push([lat / coords.length, lng / coords.length, 1]);
                }
            }
        });

        if (heatPoints.length > 0) {
            L.heatLayer(heatPoints, { radius: 25, blur: 15, maxZoom: 17 }).addTo(layerGroup);
        }
    },

    renderDuplicatesLayer(layerGroup) {
        State.duplicates.forEach(d => {
            const original = State.features.find(f => f.id === d.originalFeatureId);
            const duplicate = State.features.find(f => f.id === d.duplicateFeatureId);

            if (original && duplicate) {
                [original, duplicate].forEach(f => {
                    L.geoJSON({
                        type: "Feature",
                        geometry: { type: f.type, coordinates: f.coordinates }
                    }, {
                        style: { color: '#ef4444', weight: 3, fillOpacity: 0.2 }
                    }).addTo(layerGroup);
                });
            }
        });
    },

    fitBounds(map, layerGroup) {
        const bounds = L.featureGroup(layerGroup.getLayers()).getBounds();
        if (bounds.isValid()) {
            map.fitBounds(bounds, { padding: [20, 20], maxZoom: 15 });
        }
    }
};

const UIManager = {
    updateAll() {
        this.updatePageHeader();
        this.showActiveView();
        this.updateStats();
        this.updateLayerToggles();
        this.updateFilters();
        this.updateDuplicates();
        this.updateRecentUploads();

        // Update relevant map
        const tabMapMapping = {
            'dashboard': 'map-dashboard',
            'map': 'map-full',
            'layers': 'map-layers',
            'duplicates': 'map-duplicates'
        };

        const mapId = tabMapMapping[State.activeTab];
        if (mapId) {
            const filtered = this.getFilteredFeatures();
            MapManager.update(mapId, filtered);
        }
    },

    updatePageHeader() {
        const titles = {
            'dashboard': 'Analytics Dashboard',
            'map': 'Interactive Map',
            'upload': 'Upload KML Files',
            'layers': 'Layer Management',
            'duplicates': 'Duplicate Detection',
            'reports': 'Reports & Export'
        };
        const descriptions = {
            'dashboard': 'Monitor field activities and coverage across all projects',
            'map': 'Explore geographic boundaries and coverage areas',
            'upload': 'Upload and process KML files from field coordinators',
            'layers': 'Configure map layers and visualization options',
            'duplicates': 'Review and manage detected duplicate areas',
            'reports': 'Generate and export summary reports'
        };

        const titleEl = document.getElementById('page-title');
        const descEl = document.getElementById('page-description');
        if (titleEl) titleEl.textContent = titles[State.activeTab] || 'GeoKML Analytics';
        if (descEl) descEl.textContent = descriptions[State.activeTab] || '';
    },

    showActiveView() {
        document.querySelectorAll('[id$="-view"]').forEach(view => {
            view.classList.remove('active');
        });
        const activeView = document.getElementById(`${State.activeTab}-view`);
        if (activeView) activeView.classList.add('active');
    },

    updateStats() {
        const filtered = this.getFilteredFeatures();
        const pending = State.duplicates.filter(d => d.status === 'pending').length;
        const reviewed = State.duplicates.filter(d => d.status === 'reviewed').length;
        const dismissed = State.duplicates.filter(d => d.status === 'dismissed').length;

        const statMapping = {
            'total-features': filtered.length,
            'active-projects': new Set(State.features.map(f => f.project)).size,
            'pending-duplicates': pending,
            'field-coordinators': new Set(State.features.map(f => f.uploadedBy)).size,
            'pending-count': pending,
            'reviewed-count': reviewed,
            'dismissed-count': dismissed
        };

        Object.entries(statMapping).forEach(([id, val]) => {
            const el = document.getElementById(id);
            if (el) el.textContent = val;
        });
    },

    updateLayerToggles() {
        const containers = ['layer-toggles', 'layer-toggle-full', 'layer-toggle-layers'].map(id => document.getElementById(id)).filter(el => el);
        if (containers.length === 0) return;

        containers.forEach(c => {
            c.innerHTML = `
                <h3 class="text-lg font-semibold mb-3">Layer Groups</h3>
                ${State.layers.map(layer => `
                    <div class="layer-toggle-item">
                        <div class="d-flex align-items-center">
                            <span class="layer-color" style="background-color: ${layer.color}"></span>
                            <span class="fw-medium">${layer.name}</span>
                        </div>
                        <div class="form-check form-switch">
                            <input class="form-check-input" type="checkbox" id="layer-${layer.id}-${c.id}" 
                                   ${layer.visible ? 'checked' : ''} onchange="handleLayerToggle('${layer.id}')">
                            <label class="form-check-label" for="layer-${layer.id}-${c.id}"></label>
                        </div>
                    </div>
                `).join('')}
            `;
        });
    },

    updateFilters() {
        const projects = [...new Set(State.features.map(f => f.project))];
        const participants = [...new Set(State.features.map(f => f.uploadedBy))];

        const containers = ['filter-panel', 'filter-panel-full'].map(id => document.getElementById(id)).filter(el => el);
        if (containers.length === 0) return;

        containers.forEach(c => {
            c.innerHTML = `
                <h3 class="text-lg font-semibold mb-3">Filters</h3>
                <div class="mb-3">
                    <label class="form-label small fw-bold">Project</label>
                    <select class="form-select form-select-sm" onchange="State.filters.project = this.value; UIManager.updateAll()">
                        <option value="">All Projects</option>
                        ${projects.map(p => `<option value="${p}" ${p === State.filters.project ? 'selected' : ''}>${p}</option>`).join('')}
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label small fw-bold">Participant</label>
                    <select class="form-select form-select-sm" onchange="State.filters.participant = this.value; UIManager.updateAll()">
                        <option value="">All Participants</option>
                        ${participants.map(p => `<option value="${p}" ${p === State.filters.participant ? 'selected' : ''}>${p}</option>`).join('')}
                    </select>
                </div>
                <button class="btn btn-sm btn-outline-secondary w-100 mt-2" onclick="clearFilters()">Clear Filters</button>
            `;
        });
    },

    updateDuplicates() {
        const containers = ['duplicates-list', 'duplicates-list-full'].map(id => document.getElementById(id)).filter(el => el);
        if (containers.length === 0) return;

        if (State.duplicates.length === 0) {
            containers.forEach(c => c.innerHTML = '<div class="text-center text-muted p-4">No duplicates detected</div>');
            return;
        }

        const html = State.duplicates.map(dup => {
            const original = State.features.find(f => f.id === dup.originalFeatureId);
            const duplicate = State.features.find(f => f.id === dup.duplicateFeatureId);

            return `
                <div class="duplicate-item ${dup.status}">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <div>
                            <h6 class="mb-0">${duplicate ? duplicate.name : 'Unknown Feature'}</h6>
                            <small class="text-muted">Overlaps with: ${original ? original.name : 'Unknown'}</small>
                        </div>
                        <span class="badge ${dup.overlapPercentage > 50 ? 'bg-danger' : 'bg-warning'}">
                            ${Math.round(dup.overlapPercentage)}% Match
                        </span>
                    </div>
                    <div class="d-flex gap-2 mt-3">
                        ${dup.status === 'pending' ? `
                            <button class="btn btn-sm btn-outline-success" onclick="handleReviewDuplicate(${dup.id})">Mark Reviewed</button>
                            <button class="btn btn-sm btn-outline-secondary" onclick="handleDismissDuplicate(${dup.id})">Dismiss</button>
                        ` : `<span class="text-capitalize small fw-bold">${dup.status}</span>`}
                    </div>
                </div>
            `;
        }).join('');

        containers.forEach(c => {
            c.innerHTML = `
                <h3 class="text-lg font-semibold mb-3">Duplicate Detections</h3>
                <div class="overflow-auto" style="max-height: 400px;">
                    ${html}
                </div>
            `;
        });
    },

    updateRecentUploads() {
        const containers = ['recent-uploads', 'recent-uploads-upload'].map(id => document.getElementById(id)).filter(el => el);
        if (containers.length === 0) return;

        const html = State.uploads.map(u => `
            <div class="p-3 border-bottom">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h1 class="h6 mb-0">${u.filename}</h1>
                        <small class="text-muted">${u.project} • ${u.uploadedBy}</small>
                    </div>
                    <span class="badge ${u.status === 'completed' ? 'bg-success' : 'bg-warning'}">${u.status}</span>
                </div>
            </div>
        `).join('');

        containers.forEach(c => {
            c.innerHTML = `
                <h3 class="text-lg font-semibold mb-3">Recent Uploads</h3>
                <div class="overflow-auto" style="max-height: 400px;">
                    ${html || '<p class="text-center text-muted p-4">No recent uploads</p>'}
                </div>
            `;
        });
    },

    getFilteredFeatures() {
        return State.features.filter(f => {
            if (State.filters.project && f.project !== State.filters.project) return false;
            if (State.filters.participant && f.uploadedBy !== State.filters.participant) return false;
            return true;
        });
    },

    showToast(message, type = 'info') {
        const toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            const div = document.createElement('div');
            div.id = 'toast-container';
            div.className = 'position-fixed bottom-0 end-0 p-3';
            div.style.zIndex = '2000';
            document.body.appendChild(div);
        }

        const id = 'toast-' + Date.now();
        const colors = {
            'success': 'bg-success',
            'error': 'bg-danger',
            'warning': 'bg-warning',
            'info': 'bg-primary'
        };

        const toastHtml = `
            <div id="${id}" class="toast show align-items-center text-white ${colors[type] || colors.info} border-0 mb-2" role="alert">
                <div class="d-flex">
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;

        document.getElementById('toast-container').insertAdjacentHTML('beforeend', toastHtml);
        setTimeout(() => {
            const el = document.getElementById(id);
            if (el) el.remove();
        }, 4000);
    }
};

// --- Command Handlers ---

function switchTab(tab) {
    State.activeTab = tab;
    UIManager.updateAll();

    // Smooth transition for Sidebar
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.tab === tab);
    });

    if (tab === 'reports') {
        // Show the initial reports view with buttons but no report content
        const view = document.getElementById('reports-view');
        if (view) {
            view.innerHTML = `
                <div class="glass-panel p-5 text-center">
                    <i class="bi bi-bar-chart-line fs-1 text-primary mb-4"></i>
                    <h3 class="text-xl font-semibold mb-2">Reports & Export</h3>
                    <p class="text-muted mb-4">
                        Generate comprehensive reports on field coverage, participant activity, and duplicate
                        detections.
                    </p>
                    <div class="d-flex justify-content-center gap-3">
                        <button id="generate-report-btn" class="btn btn-primary px-4">
                            <i class="bi bi-file-earmark-pdf me-2"></i>
                            Generate Coverage Report
                        </button>
                        <button id="export-data-btn" class="btn btn-secondary px-4">
                            <i class="bi bi-download me-2"></i>
                            Export All Data
                        </button>
                    </div>
                </div>
            `;
            setupReportListeners();
        }
    }
}

function handleLayerToggle(layerId) {
    const layer = State.layers.find(l => l.id === layerId);
    if (layer) {
        layer.visible = !layer.visible;
        UIManager.updateAll();
    }
}

function clearFilters() {
    State.filters = { participant: null, project: null, region: null, dateFrom: null, dateTo: null };
    document.getElementById('filter-project').value = "";
    document.getElementById('filter-participant').value = "";
    UIManager.updateAll();
}

async function handleReviewDuplicate(id) {
    if (await ApiService.updateDuplicateStatus(id, 'reviewed')) {
        const dup = State.duplicates.find(d => d.id === id);
        if (dup) dup.status = 'reviewed';
        UIManager.updateAll();
        UIManager.showToast('Duplicate marked as reviewed', 'success');
    }
}

async function handleDismissDuplicate(id) {
    if (await ApiService.updateDuplicateStatus(id, 'dismissed')) {
        const dup = State.duplicates.find(d => d.id === id);
        if (dup) dup.status = 'dismissed';
        UIManager.updateAll();
        UIManager.showToast('Duplicate dismissed', 'info');
    }
}

function initializeUploadPanel() {
    const dropArea = document.getElementById('upload-drop-area');
    const fileInput = document.getElementById('file-input');

    if (!dropArea || !fileInput) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(evt => {
        dropArea.addEventListener(evt, e => {
            e.preventDefault();
            e.stopPropagation();
        });
    });

    dropArea.addEventListener('dragover', () => dropArea.classList.add('drag-over'));
    dropArea.addEventListener('dragleave', () => dropArea.classList.remove('drag-over'));
    dropArea.addEventListener('drop', e => {
        dropArea.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect(files[0]);
        }
    });
    
    // Add click event to trigger file input
    dropArea.addEventListener('click', (e) => {
        // Only trigger file input if the click is not on the actual input or a button
        if (e.target.tagName !== 'INPUT' && e.target.tagName !== 'BUTTON') {
            fileInput.click();
        }
    });

    fileInput.addEventListener('change', e => {
        if (e.target.files.length > 0) handleFileSelect(e.target.files[0]);
    });
    
    // Set a default value for the uploader field
    const uploaderInput = document.getElementById('upload-uploader');
    if (uploaderInput && !uploaderInput.value) {
        uploaderInput.value = 'Field Coordinator';
    }
}

function handleFileSelect(file) {
    const dropArea = document.getElementById('upload-drop-area');
    
    // Store the selected file globally
    selectedFile = file;
    
    if (dropArea) {
        dropArea.innerHTML = `
            <i class="bi bi-file-earmark-check fs-1 text-success mb-3"></i>
            <h5>${file.name}</h5>
            <p class="text-muted small">${(file.size / 1024).toFixed(1)} KB</p>
            <button class="btn btn-sm btn-outline-secondary mt-2" onclick="clearFileSelection()">Clear Selection</button>
        `;
        dropArea.classList.add('success');
    }
}

function clearFileSelection() {
    const dropArea = document.getElementById('upload-drop-area');
    const fileInput = document.getElementById('file-input');
    
    if (dropArea && fileInput) {
        fileInput.value = '';
        dropArea.innerHTML = `
            <i class="bi bi-cloud-arrow-up fs-1 text-primary mb-3"></i>
            <h5>Drag & Drop KML/KMZ</h5>
            <p class="text-muted">Or click to browse your files</p>
            <input type="file" id="file-input" hidden accept=".kml,.kmz">
        `;
        dropArea.classList.remove('success');
        
        // Clear the globally stored file
        selectedFile = null;
        
        // Reattach event listeners
        initializeUploadPanel();
    }
}

async function handleUpload() {
    // Use the globally stored file instead of trying to access the input element
    const file = selectedFile;
    const project = document.getElementById('upload-project')?.value;
    const uploader = document.getElementById('upload-uploader')?.value?.trim();
    const region = document.getElementById('upload-region')?.value;

    if (!file || !project) return UIManager.showToast('Please select a file and project', 'error');
    if (!uploader) return UIManager.showToast('Please enter your name', 'error');

    const btn = document.getElementById('upload-btn');
    const oldHtml = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';

    try {
        const fd = new FormData();
        fd.append('file', file);
        fd.append('project_name', project);
        fd.append('region', region || 'General');
        fd.append('uploaded_by_name', uploader);

        await ApiService.uploadFile(fd);
        UIManager.showToast('Upload successful!', 'success');
        await fetchData();
        switchTab('dashboard');
        
        // Reset the selected file after successful upload
        selectedFile = null;
    } catch (e) {
        console.error('Upload failed:', e);
        UIManager.showToast(`Upload failed: ${e.message}`, 'error');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = oldHtml;
        }
    }
}

function setupReportListeners() {
    document.getElementById('generate-report-btn')?.addEventListener('click', generateReport);
    document.getElementById('export-data-btn')?.addEventListener('click', () => {
        UIManager.showToast('Exporting data...');
        window.location.href = `${Config.API_BASE}/features/export_csv/`;
    });
}

async function generateReport() {
    const view = document.getElementById('reports-view');
    if (!view) return;
    
    // Show loading state
    view.innerHTML = `
        <div class="glass-panel p-5 text-center">
            <i class="bi bi-bar-chart-line fs-1 text-primary mb-4"></i>
            <h3 class="text-xl font-semibold mb-2">Reports & Export</h3>
            <p class="text-muted mb-4">
                Generate comprehensive reports on field coverage, participant activity, and duplicate
                detections.
            </p>
            <div class="d-flex justify-content-center gap-3 mb-4">
                <button id="generate-report-btn" class="btn btn-primary px-4">
                    <i class="bi bi-file-earmark-pdf me-2"></i>
                    Generate Coverage Report
                </button>
                <button id="export-data-btn" class="btn btn-secondary px-4">
                    <i class="bi bi-download me-2"></i>
                    Export All Data
                </button>
            </div>
            <div class="text-center my-4">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-2">Generating report...</p>
            </div>
        </div>
    `;
    
    // Re-attach event listeners after updating the HTML
    setupReportListeners();
    
    try {
        // Fetch fresh stats data
        const stats = await ApiService.fetchStats();
        if (stats) {
            State.stats.projectBreakdown = stats.project_breakdown || [];
            State.stats.coordinatorBreakdown = stats.coordinator_breakdown || [];
        }
        
        // Generate the report content with the fresh data
        const reportContent = `
            <div class="glass-panel p-4">
                <h3 class="text-xl font-bold mb-4">Project Summary Report</h3>
                <div class="row g-4">
                    <div class="col-md-6 border-end">
                        <h6 class="mb-3">Breakdown by Project</h6>
                        <ul class="list-group list-group-flush">
                            ${State.stats.projectBreakdown.map(p => `
                                <li class="list-group-item d-flex justify-content-between align-items-center px-0">
                                    <span>${p.name}</span>
                                    <span class="badge bg-primary rounded-pill">${p.count}</span>
                                </li>
                            `).join('')}
                        </ul>
                    </div>
                    <div class="col-md-6 ps-md-4">
                        <h6 class="mb-3">Coordinator Activity</h6>
                        <ul class="list-group list-group-flush">
                            ${State.stats.coordinatorBreakdown.map(c => `
                                <li class="list-group-item d-flex justify-content-between align-items-center px-0">
                                    <span>${c.name}</span>
                                    <span class="badge bg-info rounded-pill">${c.count}</span>
                                </li>
                            `).join('')}
                        </ul>
                    </div>
                </div>
                <div class="mt-4 pt-3 border-top text-muted small d-flex justify-content-between">
                    <span>Total Coverage Items: ${State.features.length}</span>
                    <span>Generated ${new Date().toLocaleString()}</span>
                </div>
            </div>
        `;
        
        // Update the view with both buttons and report content
        view.innerHTML = `
            <div class="glass-panel p-5 text-center">
                <i class="bi bi-bar-chart-line fs-1 text-primary mb-4"></i>
                <h3 class="text-xl font-semibold mb-2">Reports & Export</h3>
                <p class="text-muted mb-4">
                    Generate comprehensive reports on field coverage, participant activity, and duplicate
                    detections.
                </p>
                <div class="d-flex justify-content-center gap-3 mb-4">
                    <button id="generate-report-btn" class="btn btn-primary px-4">
                        <i class="bi bi-file-earmark-pdf me-2"></i>
                        Generate Coverage Report
                    </button>
                    <button id="export-data-btn" class="btn btn-secondary px-4">
                        <i class="bi bi-download me-2"></i>
                        Export All Data
                    </button>
                </div>
            </div>
            ${reportContent}
        `;
    } catch (error) {
        console.error('Report generation failed:', error);
        view.innerHTML = `
            <div class="glass-panel p-5 text-center">
                <i class="bi bi-bar-chart-line fs-1 text-primary mb-4"></i>
                <h3 class="text-xl font-semibold mb-2">Reports & Export</h3>
                <p class="text-muted mb-4">
                    Generate comprehensive reports on field coverage, participant activity, and duplicate
                    detections.
                </p>
                <div class="d-flex justify-content-center gap-3 mb-4">
                    <button id="generate-report-btn" class="btn btn-primary px-4">
                        <i class="bi bi-file-earmark-pdf me-2"></i>
                        Generate Coverage Report
                    </button>
                    <button id="export-data-btn" class="btn btn-secondary px-4">
                        <i class="bi bi-download me-2"></i>
                        Export All Data
                    </button>
                </div>
                <div class="alert alert-danger mt-4" role="alert">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    Failed to generate report: ${error.message || 'Unknown error'}
                </div>
            </div>
        `;
    }
    
    // Re-attach event listeners after updating the HTML
    setupReportListeners();
}

async function fetchData() {
    try {
        const [stats, features, duplicates, uploads] = await Promise.all([
            ApiService.fetchStats(),
            ApiService.fetchFeatures(),
            ApiService.fetchDuplicates(),
            ApiService.fetchUploads()
        ]);

        if (stats) {
            State.stats.projectBreakdown = stats.project_breakdown || [];
            State.stats.coordinatorBreakdown = stats.coordinator_breakdown || [];
        }

        State.features = features;
        State.duplicates = duplicates;
        State.uploads = uploads;

        UIManager.updateAll();
    } catch (error) {
        console.error('Data sync failed:', error);
        UIManager.showToast('Failed to sync data with server', 'error');
    }
}

// Store selected file globally
let selectedFile = null;

// --- Entry Point ---

document.addEventListener('DOMContentLoaded', () => {
    // Initial Sidebar Event Delegation
    document.querySelectorAll('.nav-item[data-tab]').forEach(item => {
        item.addEventListener('click', () => switchTab(item.dataset.tab));
    });

    // Sidebar Toggle
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('main-content');

    if (sidebarToggle && sidebar && mainContent) {
        sidebarToggle.addEventListener('click', () => {
            sidebar.classList.toggle('collapsed');
            mainContent.classList.toggle('expanded');
        });
    }

    // Filter Listeners
    document.getElementById('filter-project')?.addEventListener('change', (e) => {
        State.filters.project = e.target.value;
        UIManager.updateAll();
    });

    document.getElementById('filter-participant')?.addEventListener('change', (e) => {
        State.filters.participant = e.target.value;
        UIManager.updateAll();
    });

    // Initialize Global Access for handlers if needed
    window.handleLayerToggle = handleLayerToggle;
    window.handleReviewDuplicate = handleReviewDuplicate;
    window.handleDismissDuplicate = handleDismissDuplicate;
    window.clearFilters = clearFilters;
    window.handleUpload = handleUpload;
    window.clearFileSelection = clearFileSelection;

    setupReportListeners();
    initializeUploadPanel();
    fetchData();
});