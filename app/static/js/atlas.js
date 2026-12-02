/** Atlas Cartográfico de Terroirs & Bodegas D.O. (Tab 1). */

import {
    BASEMAP_PROVIDERS,
    COUNTRY_BOUNDS,
    EUROPE_DEFAULT_VIEW,
    escapeHtml,
    showToast,
    state,
    translateWineType
} from "./api.js";
import { buildRadarConfig } from "./charts.js";

const EUROPE_SVG_POLYGONS = [
    { country: "Inglaterra", label: "INGLATERRA", labelPos: [-1.4, 52.0], points: [[-5.5, 50.1], [-4.2, 50.3], [-2.0, 50.6], [-0.2, 50.8], [1.4, 51.1], [1.7, 52.5], [0.3, 53.0], [-0.1, 54.0], [-1.6, 55.6], [-3.2, 55.0], [-3.1, 53.4], [-4.8, 52.8], [-5.2, 51.7], [-3.3, 51.4], [-4.6, 51.1], [-5.5, 50.1]] },
    { country: "España", label: "ESPAÑA", labelPos: [-4.0, 40.1], points: [[-9.3, 43.0], [-7.5, 43.7], [-4.5, 43.5], [-1.8, 43.4], [0.5, 42.8], [3.3, 42.4], [2.2, 41.3], [0.7, 40.7], [-0.4, 39.4], [0.2, 38.7], [-1.0, 37.6], [-3.0, 36.7], [-5.6, 36.0], [-6.4, 36.6], [-7.5, 37.2], [-9.0, 37.0], [-9.4, 38.7], [-8.9, 41.2], [-8.8, 42.4], [-9.3, 43.0]] },
    { country: "Francia", label: "FRANCIA", labelPos: [2.3, 46.7], points: [[-4.8, 48.4], [-2.0, 48.7], [-1.8, 49.7], [0.1, 49.5], [1.8, 51.0], [4.2, 50.0], [6.2, 49.5], [8.2, 49.0], [7.6, 47.6], [6.9, 46.2], [6.8, 44.8], [7.5, 43.8], [6.2, 43.1], [4.8, 43.4], [3.1, 43.2], [3.2, 42.4], [0.5, 42.8], [-1.8, 43.4], [-1.3, 44.6], [-1.1, 46.1], [-2.3, 47.3], [-4.8, 48.4]] },
    { country: "Francia", label: "", labelPos: null, points: [[8.7, 42.6], [9.5, 43.0], [9.5, 41.4], [8.6, 42.0], [8.7, 42.6]] },
    { country: "Italia", label: "ITALIA", labelPos: [12.5, 43.2], points: [[6.7, 45.1], [7.6, 46.0], [9.5, 46.3], [11.5, 47.0], [13.7, 46.5], [13.9, 45.6], [12.3, 45.4], [12.6, 44.0], [13.8, 43.3], [14.9, 42.1], [16.1, 41.9], [16.1, 41.2], [18.4, 40.1], [18.3, 39.8], [16.8, 40.3], [16.5, 39.5], [17.1, 38.9], [16.2, 38.0], [15.6, 38.1], [15.8, 39.2], [15.1, 40.2], [14.1, 40.8], [12.5, 41.6], [11.1, 42.4], [10.3, 43.7], [9.6, 44.1], [8.9, 44.4], [7.5, 43.8], [6.7, 45.1]] },
    { country: "Italia", label: "", labelPos: null, points: [[12.4, 37.9], [13.8, 38.1], [15.6, 38.2], [15.1, 36.7], [13.6, 37.1], [12.5, 37.6], [12.4, 37.9]] },
    { country: "Italia", label: "", labelPos: null, points: [[8.2, 40.9], [9.4, 41.2], [9.8, 40.4], [9.5, 39.1], [8.4, 39.1], [8.2, 40.9]] }
];

export function populateAtlasDishSelect() {
    const select = document.getElementById("atlas-radar-dish-select");
    if (!select || state.allDishes.length === 0) return;
    select.innerHTML = state.allDishes.map(d =>
        `<option value="${escapeHtml(d.id)}" ${d.id === state.selectedDishId ? "selected" : ""}>${escapeHtml(d.name)} (${escapeHtml(d.category)})</option>`
    ).join("");
}

export function fitAtlasToCurrentScope(animate = true) {
    if (!state.leafletMap) return;
    const targetBounds = (state.selectedCountry && COUNTRY_BOUNDS[state.selectedCountry])
        ? COUNTRY_BOUNDS[state.selectedCountry]
        : COUNTRY_BOUNDS[""];
    if (animate) {
        state.leafletMap.flyToBounds(targetBounds, { padding: [24, 24], duration: 0.75 });
    } else {
        state.leafletMap.fitBounds(targetBounds, { padding: [24, 24], animate: false });
    }
}

export async function initAtlas() {
    await loadAtlasLayer(state.activeAtlasLayer);
}

export async function filterAtlasByCountry(country, activeBtn) {
    state.selectedCountry = country;
    state.selectedDo = "";
    document.querySelectorAll("#country-pills-bar .country-pill").forEach(b => b.classList.remove("is-active"));
    if (activeBtn) activeBtn.classList.add("is-active");

    const labelEl = document.getElementById("atlas-selected-country-label");
    if (labelEl) {
        const totalCountries = new Set(state.allRegions.map(r => r.country).filter(Boolean)).size || 4;
        labelEl.textContent = country ? `${country} · Atlas Regional` : `Europa (${totalCountries} Países)`;
    }

    await loadAtlasLayer(state.activeAtlasLayer);
    fitAtlasToCurrentScope(true);
}

export async function filterAtlasByWineType(wineType, activeBtn) {
    state.selectedAtlasWineType = wineType;
    state.selectedDo = "";
    document.querySelectorAll("#atlas-wine-type-pills-bar .atlas-type-pill").forEach(b => b.classList.remove("is-active"));
    if (activeBtn) activeBtn.classList.add("is-active");

    const labelEl = document.getElementById("atlas-selected-type-label");
    if (labelEl) {
        labelEl.textContent = wineType ? translateWineType(wineType) : "Todos los tipos";
    }

    await loadAtlasLayer(state.activeAtlasLayer);
    fitAtlasToCurrentScope(true);
}

export async function loadAtlasLayer(layer) {
    try {
        const params = new URLSearchParams({ layer });
        if (state.selectedCountry) params.set("country", state.selectedCountry);
        if (state.selectedAtlasWineType) params.set("wine_type", state.selectedAtlasWineType);
        const res = await fetch(`/api/v1/atlas/geojson?${params.toString()}`);
        if (!res.ok) throw new Error("Fallo al obtener GeoJSON del Atlas.");
        const data = await res.json();
        state.atlasFeatures = data.features || [];

        const badge = document.getElementById("atlas-status-badge");
        const uniqueDos = new Set(state.atlasFeatures.map(f => f.properties.appellation)).size;
        if (badge) {
            const wineriesCount = state.atlasFeatures.filter(f => f.properties.feature_type === "winery").length;
            const regionsCount = state.atlasFeatures.filter(f => f.properties.feature_type === "region").length;
            if (layer === "regions") badge.textContent = `${regionsCount} Regiones`;
            else if (layer === "all") badge.textContent = `${regionsCount} Regiones · ${wineriesCount} Bodegas`;
            else badge.textContent = `${uniqueDos} Regiones · ${wineriesCount} Bodegas`;
        }

        const doLabelEl = document.getElementById("atlas-selected-do-label");
        if (doLabelEl && !state.selectedDo) {
            doLabelEl.textContent = `Todas las regiones (${uniqueDos} D.O.)`;
        }

        populateDoPills();

        if (state.atlasFeatures.length > 0) {
            const matchingDo = state.selectedDo ? state.atlasFeatures.find(f => f.properties.appellation === state.selectedDo) : null;
            selectAtlasFeature(matchingDo || state.atlasFeatures[0]);
        } else {
            state.activeAtlasFeature = null;
            const listEl = document.getElementById("terroir-wineries-list");
            if (listEl) {
                listEl.innerHTML = `<p class="text-xs italic text-walnut py-2">No hay bodegas catalogadas para esta combinación de país y tipo de vino.</p>`;
            }
            const countEl = document.getElementById("terroir-winery-count");
            if (countEl) countEl.textContent = "0 bodegas";
        }

        if (state.activeBasemapId !== "svg-offline" && typeof L !== "undefined" && typeof L.map === "function") {
            initLeafletAtlas();
        } else {
            initSvgFallbackAtlas();
        }
    } catch (err) {
        console.warn("Leaflet offline o error GeoJSON, activando fallback SVG:", err);
        initSvgFallbackAtlas();
    }
}

export function populateDoPills() {
    const container = document.getElementById("do-pills-bar");
    if (!container) return;
    const dos = [...new Set(state.atlasFeatures.map(f => f.properties.appellation))].sort();

    container.innerHTML = `<button type="button" data-do="" class="do-pill px-3 py-1.5 rounded-sm ${state.selectedDo === "" ? "is-active" : ""} cursor-pointer">Todas (${dos.length} D.O.)</button>`;

    dos.forEach(doName => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.setAttribute("data-do", doName);
        btn.className = `do-pill px-3 py-1.5 rounded-sm cursor-pointer ${state.selectedDo === doName ? "is-active" : ""}`;
        btn.textContent = doName.replace("D.O.Ca. ", "").replace("D.O.Q. ", "").replace("D.O. ", "");
        btn.addEventListener("click", () => filterAtlasByDo(doName, btn));
        container.appendChild(btn);
    });

    const allBtn = container.querySelector('button[data-do=""]');
    if (allBtn) {
        allBtn.addEventListener("click", () => filterAtlasByDo("", allBtn));
    }
}

export function filterAtlasByDo(doName, activeBtn) {
    state.selectedDo = doName;
    document.querySelectorAll("#do-pills-bar .do-pill").forEach(b => b.classList.remove("is-active"));
    if (activeBtn) activeBtn.classList.add("is-active");

    const uniqueDos = new Set(state.atlasFeatures.map(f => f.properties.appellation)).size;
    document.getElementById("atlas-selected-do-label").textContent = doName || `Todas las regiones (${uniqueDos} D.O.)`;

    const matching = doName ? state.atlasFeatures.filter(f => f.properties.appellation === doName) : state.atlasFeatures;
    if (matching.length > 0) {
        selectAtlasFeature(matching[0]);
    }

    if (state.leafletMap) {
        if (doName && matching.length > 0) {
            const first = matching[0];
            state.leafletMap.setView([first.geometry.coordinates[1], first.geometry.coordinates[0]], 8, { animate: true });
        } else {
            fitAtlasToCurrentScope(true);
        }
    }

    highlightSvgMarkers(doName);
}

export function resolveSensoryForAtlasFeature(feature) {
    const p = feature.properties;
    if (p.sensory) return { sensory: p.sensory, wine: p };
    const doWines = state.allWines.filter(
        w => w.appellation === p.appellation && (!state.selectedAtlasWineType || w.wine_type === state.selectedAtlasWineType)
    );
    if (doWines.length === 0) {
        return {
            sensory: { body: 6.5, acidity: 6.5, tannins: 6.0, fruit: 7.0, oak: 6.0 },
            wine: { name: p.appellation, winery: `${p.winery_count || 3} bodegas`, appellation: p.appellation, price_eur: 28, tasting_notes: p.description || p.winery_catalog_summary || "" }
        };
    }
    const avg = (key) => Number((doWines.reduce((s, w) => s + w.sensory[key], 0) / doWines.length).toFixed(1));
    return {
        sensory: {
            body: avg("body"),
            acidity: avg("acidity"),
            tannins: avg("tannins"),
            fruit: avg("fruit"),
            oak: avg("oak")
        },
        wine: {
            id: doWines[0].id,
            name: `${p.appellation} (Perfil Medio)`,
            winery: `${doWines.length} bodegas catalogadas`,
            appellation: p.appellation,
            price_eur: Number((doWines.reduce((s, w) => s + w.price_eur, 0) / doWines.length).toFixed(2)),
            tasting_notes: p.description || doWines[0].tagline || ""
        }
    };
}

export function computeClientCompatibility(a, b) {
    const sq = (a.body - b.body) ** 2 + (a.acidity - b.acidity) ** 2 + (a.tannins - b.tannins) ** 2 + (a.fruit - b.fruit) ** 2 + (a.oak - b.oak) ** 2;
    const maxDist = Math.sqrt(5 * 81);
    return Math.max(0, Math.min(100, 100 * (1 - Math.sqrt(sq) / maxDist)));
}

export function updateAtlasRadar(feature) {
    const resolved = resolveSensoryForAtlasFeature(feature);
    const wineSensory = resolved.sensory;
    const info = resolved.wine;

    const dishSelect = document.getElementById("atlas-radar-dish-select");
    const refDishId = (dishSelect && dishSelect.value) ? dishSelect.value : state.selectedDishId;
    const dish = state.allDishes.find(d => d.id === refDishId) || { name: "Plato de referencia", target_sensory: { body: 7, acidity: 7, tannins: 7, fruit: 7, oak: 7 } };
    const target = dish.target_sensory;

    const score = computeClientCompatibility(target, wineSensory);
    document.getElementById("atlas-radar-score").textContent = `${score.toFixed(1)}% afinidad`;
    document.getElementById("atlas-radar-title").textContent = info.name;
    document.getElementById("atlas-radar-subtitle").textContent = `${info.winery} · ${info.appellation} · ${(info.price_eur || 0).toFixed(2)} €`;
    document.getElementById("atlas-radar-notes").textContent = info.tagline || info.tasting_notes || "";

    document.getElementById("atlas-val-body").textContent = wineSensory.body.toFixed(1);
    document.getElementById("atlas-val-acidity").textContent = wineSensory.acidity.toFixed(1);
    document.getElementById("atlas-val-tannins").textContent = wineSensory.tannins.toFixed(1);
    document.getElementById("atlas-val-fruit").textContent = wineSensory.fruit.toFixed(1);
    document.getElementById("atlas-val-oak").textContent = wineSensory.oak.toFixed(1);

    const canvas = document.getElementById("atlasRadarChart");
    if (canvas && typeof Chart !== "undefined") {
        const ctx = canvas.getContext("2d");
        if (state.radarChart) state.radarChart.destroy();
        state.radarChart = new Chart(ctx, buildRadarConfig(target, wineSensory, info.name, dish.name));
    }
}

export function selectAtlasFeature(feature) {
    state.activeAtlasFeature = feature;
    const p = feature.properties;

    document.getElementById("terroir-community").textContent = p.autonomous_community || "España";
    document.getElementById("terroir-altitude").textContent = p.altitude_range_m ? `${p.altitude_range_m}` : `${p.altitude_m || 500} m altitud`;
    document.getElementById("terroir-do-name").textContent = p.appellation;
    document.getElementById("terroir-tagline").textContent = p.tagline || p.description || p.winery_catalog_summary || "";
    document.getElementById("terroir-climate").textContent = p.climate;
    document.getElementById("terroir-soil").textContent = p.soil;
    document.getElementById("terroir-grape").textContent = p.signature_grape;

    const isRegion = p.feature_type === "region";
    const doWines = state.allWines.filter(
        w => w.appellation === p.appellation && (!state.selectedAtlasWineType || w.wine_type === state.selectedAtlasWineType)
    );
    document.getElementById("terroir-winery").textContent = isRegion ? `${p.winery_count || doWines.length} bodegas en D.O.` : p.winery;
    document.getElementById("terroir-wine-name").textContent = isRegion ? (doWines[0] ? `${doWines[0].name} (${doWines[0].vintage})` : p.name) : `${p.name} (${p.vintage})`;

    const listEl = document.getElementById("terroir-wineries-list");
    const sameDoWineries = doWines.length > 0 ? doWines : state.atlasFeatures.filter(f => f.properties.appellation === p.appellation && f.properties.feature_type === "winery").map(f => f.properties);
    document.getElementById("terroir-winery-count").textContent = `${sameDoWineries.length} bodegas`;

    listEl.innerHTML = sameDoWineries.map(w => {
        const isCur = !isRegion && w.id === feature.id;
        return `
            <button type="button" data-wine-id="${escapeHtml(w.id)}" class="w-full text-left p-2 rounded flex items-center justify-between gap-2 text-xs transition cursor-pointer ${isCur ? "bg-bordeaux text-cream font-medium" : "bg-cream hover:bg-butter text-espresso"}">
                <span class="truncate">${escapeHtml(w.winery)} · ${escapeHtml(w.name)}</span>
                <span class="font-mono text-[11px] shrink-0">${(w.price_eur || 0).toFixed(2)} €</span>
            </button>
        `;
    }).join("");

    listEl.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("click", () => {
            const wid = btn.getAttribute("data-wine-id");
            const foundFeature = state.atlasFeatures.find(f => f.id === wid);
            if (foundFeature) {
                selectAtlasFeature(foundFeature);
                if (state.leafletMap) {
                    state.leafletMap.setView([foundFeature.geometry.coordinates[1], foundFeature.geometry.coordinates[0]], 8, { animate: true });
                }
            } else {
                const foundWine = state.allWines.find(w => w.id === wid);
                if (foundWine) {
                    selectAtlasFeature({
                        id: foundWine.id,
                        geometry: { coordinates: [foundWine.longitude, foundWine.latitude] },
                        properties: { ...foundWine, feature_type: "winery", soil: foundWine.soil_type, signature_grape: p.signature_grape, autonomous_community: p.autonomous_community }
                    });
                }
            }
        });
    });

    updateAtlasRadar(feature);
}

export function syncBasemapButtons(providerId) {
    document.querySelectorAll(".atlas-basemap-btn").forEach(btn => {
        const isActive = btn.getAttribute("data-basemap") === providerId;
        btn.classList.toggle("is-active", isActive);
        btn.classList.toggle("text-walnut", !isActive);
    });
}

export function toggleAtlasSvgVisibility(showSvg) {
    const mapDiv = document.getElementById("atlas-map");
    const fallbackDiv = document.getElementById("atlas-svg-fallback");
    if (mapDiv) mapDiv.classList.toggle("hidden", showSvg);
    if (fallbackDiv) {
        fallbackDiv.classList.toggle("hidden", !showSvg);
        fallbackDiv.classList.toggle("flex", showSvg);
    }
}

export function switchBasemapProvider(providerId) {
    if (providerId === "svg-offline") {
        initSvgFallbackAtlas();
        return;
    }
    if (typeof L === "undefined" || typeof L.map !== "function") {
        initSvgFallbackAtlas();
        showToast("Leaflet.js no disponible sin conexión; manteniendo Atlas SVG.", { variant: "warning" });
        return;
    }
    state.activeBasemapId = BASEMAP_PROVIDERS[providerId] ? providerId : "osm-editorial";
    initLeafletAtlas();
    setTimeout(() => {
        if (state.atlasMap) {
            state.atlasMap.invalidateSize();
            if (!state.selectedDo) fitAtlasToCurrentScope(false);
        }
    }, 60);
}

export function applyLeafletBasemap(providerId) {
    if (!state.leafletMap) return;
    const resolvedId = BASEMAP_PROVIDERS[providerId] ? providerId : "osm-editorial";
    const cfg = BASEMAP_PROVIDERS[resolvedId];
    state.activeBasemapId = resolvedId;
    syncBasemapButtons(resolvedId);
    toggleAtlasSvgVisibility(false);

    if (state.activeTileLayer) {
        state.leafletMap.removeLayer(state.activeTileLayer);
        state.activeTileLayer = null;
    }
    state.consecutiveTileErrors = 0;

    const tileLayer = L.tileLayer(cfg.url, cfg.options);
    tileLayer.on("tileload", () => {
        state.consecutiveTileErrors = 0;
    });
    tileLayer.on("tileerror", () => {
        if (state.activeTileLayer !== tileLayer) return;
        state.consecutiveTileErrors += 1;
        if (state.consecutiveTileErrors >= state.maxConsecutiveTileErrors) {
            const fallbackTarget = cfg.nextFallback;
            console.warn(`Basemap '${resolvedId}' tileerror threshold reached; failing over to '${fallbackTarget}'.`);
            if (fallbackTarget && BASEMAP_PROVIDERS[fallbackTarget]) {
                applyLeafletBasemap(fallbackTarget);
                showToast("Conmutado a mapa IGN España (CC-BY 4.0) por indisponibilidad de teselas.", { variant: "warning" });
            } else {
                initSvgFallbackAtlas();
                showToast("Activado Atlas Vectorial SVG Offline (sin conexión a teselas).", { variant: "warning" });
            }
        }
    });

    state.activeTileLayer = tileLayer.addTo(state.leafletMap);
}

export function initLeafletAtlas() {
    try {
        if (state.activeBasemapId === "svg-offline") {
            initSvgFallbackAtlas();
            return;
        }
        const mapEl = document.getElementById("atlas-map");
        if (!mapEl) return;
        toggleAtlasSvgVisibility(false);

        if (!state.leafletMap) {
            state.leafletMap = L.map("atlas-map", {
                center: EUROPE_DEFAULT_VIEW.center,
                zoom: EUROPE_DEFAULT_VIEW.zoom,
                zoomSnap: 0.25,
                zoomDelta: 0.5,
                zoomControl: true,
                attributionControl: true
            });
            if (state.leafletMap.attributionControl) {
                state.leafletMap.attributionControl.setPrefix(false);
            }
            state.atlasMap = state.leafletMap;
            fitAtlasToCurrentScope(false);
        }

        applyLeafletBasemap(state.activeBasemapId);

        if (state.activeTab !== "atlas") {
            state.atlasNeedsInitialCenter = true;
        }

        state.mapMarkers.forEach(m => state.leafletMap.removeLayer(m.marker));
        state.mapMarkers = [];

        const wineryIcon = L.divIcon({
            className: "custom-pin",
            html: '<div class="custom-pin-inner"></div>',
            iconSize: [20, 20],
            iconAnchor: [10, 10]
        });
        const regionIcon = L.divIcon({
            className: "custom-region-pin",
            html: '<div class="custom-region-pin-inner"></div>',
            iconSize: [26, 26],
            iconAnchor: [13, 13]
        });

        state.atlasFeatures.forEach(feat => {
            const coords = feat.geometry.coordinates;
            const isRegion = feat.properties.feature_type === "region";
            const marker = L.marker([coords[1], coords[0]], { icon: isRegion ? regionIcon : wineryIcon }).addTo(state.leafletMap);
            const tooltipHtml = isRegion
                ? `<strong>${escapeHtml(feat.properties.appellation)}</strong><br><span style="font-size:11px;color:#6A5A4F">${feat.properties.winery_count || 3} bodegas · ${escapeHtml(feat.properties.autonomous_community)}</span>`
                : `<strong>${escapeHtml(feat.properties.winery)}</strong><br><span style="font-size:11px;color:#6A5A4F">${escapeHtml(feat.properties.appellation)} · ${escapeHtml(feat.properties.name)}</span>`;
            marker.bindTooltip(tooltipHtml, { direction: "top", offset: [0, -8] });
            marker.on("click", () => selectAtlasFeature(feat));
            state.mapMarkers.push({ marker, feature: feat });
        });
    } catch (err) {
        console.error("Leaflet init error, switching to SVG fallback:", err);
        initSvgFallbackAtlas();
    }
}

function buildSvgAtlasFeaturesFallback() {
    const matchesCountry = (c) => !state.selectedCountry || c === state.selectedCountry;
    const matchesType = (t) => !state.selectedAtlasWineType || t === state.selectedAtlasWineType;
    const wineFeats = state.allWines
        .filter(w => matchesCountry(w.country) && matchesType(w.wine_type))
        .map(w => ({
            id: w.id,
            geometry: { coordinates: [w.longitude, w.latitude] },
            properties: {
                ...w,
                feature_type: "winery",
                soil: w.soil_type,
                signature_grape: "Varietal de la D.O.",
                autonomous_community: w.country
            }
        }));
    const activeDos = new Set(wineFeats.map(f => f.properties.appellation));
    const regionFeats = state.allRegions
        .filter(r => matchesCountry(r.country) && (!state.selectedAtlasWineType || activeDos.has(r.appellation)) && Array.isArray(r.coordinates) && r.coordinates.length === 2)
        .map(r => ({
            id: `region-${r.appellation.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`,
            geometry: { coordinates: r.coordinates },
            properties: {
                ...r,
                name: r.appellation,
                feature_type: "region",
                climate: r.climate_type,
                winery_count: r.wine_count
            }
        }));
    if (state.activeAtlasLayer === "regions") return regionFeats;
    if (state.activeAtlasLayer === "all") return [...regionFeats, ...wineFeats];
    return wineFeats;
}

export function initSvgFallbackAtlas() {
    state.activeBasemapId = "svg-offline";
    syncBasemapButtons("svg-offline");
    toggleAtlasSvgVisibility(true);
    const canvas = document.getElementById("svg-map-canvas");
    if (!canvas) return;

    const featuresToPlot = state.atlasFeatures.length > 0 ? state.atlasFeatures : buildSvgAtlasFeaturesFallback();
    const svgW = 760;
    const svgH = 420;
    const padX = 36;
    const padY = 26;

    let latMin = 35.2;
    let latMax = 53.2;
    let lonMin = -10.2;
    let lonMax = 19.2;
    if (state.selectedCountry && COUNTRY_BOUNDS[state.selectedCountry]) {
        const b = COUNTRY_BOUNDS[state.selectedCountry];
        latMin = b[0][0] - 0.6;
        lonMin = b[0][1] - 0.8;
        latMax = b[1][0] + 0.6;
        lonMax = b[1][1] + 0.8;
    }

    const midLatRad = (((latMin + latMax) / 2) * Math.PI) / 180;
    const cosLat = Math.max(0.55, Math.cos(midLatRad));
    const lonSpanEff = (lonMax - lonMin) * cosLat;
    const latSpan = latMax - latMin;
    const scale = Math.min((svgW - padX * 2) / lonSpanEff, (svgH - padY * 2) / latSpan);
    const offsetX = (svgW - lonSpanEff * scale) / 2;
    const offsetY = (svgH - latSpan * scale) / 2;

    const lonToX = (lon) => offsetX + (lon - lonMin) * cosLat * scale;
    const latToY = (lat) => offsetY + (latMax - lat) * scale;

    let svgContent = `
        <svg viewBox="0 0 ${svgW} ${svgH}" preserveAspectRatio="xMidYMid meet" class="w-full h-full select-none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Mapa vectorial europeo offline de regiones y bodegas">
            <rect x="0" y="0" width="${svgW}" height="${svgH}" rx="4" fill="#F7F2E8" />
    `;

    for (let lat = 36; lat <= 52; lat += 4) {
        if (lat < latMin || lat > latMax) continue;
        const y = latToY(lat).toFixed(1);
        svgContent += `<line x1="12" y1="${y}" x2="${svgW - 12}" y2="${y}" stroke="rgba(35, 27, 22, 0.06)" stroke-width="0.8" stroke-dasharray="2 4" />`;
    }
    for (let lon = -8; lon <= 16; lon += 4) {
        if (lon < lonMin || lon > lonMax) continue;
        const x = lonToX(lon).toFixed(1);
        svgContent += `<line x1="${x}" y1="12" x2="${x}" y2="${svgH - 12}" stroke="rgba(35, 27, 22, 0.06)" stroke-width="0.8" stroke-dasharray="2 4" />`;
    }

    EUROPE_SVG_POLYGONS.forEach(poly => {
        const isSelectedCountry = !state.selectedCountry || poly.country === state.selectedCountry;
        const pathD = poly.points
            .map((pt, idx) => `${idx === 0 ? "M" : "L"} ${lonToX(pt[0]).toFixed(1)} ${latToY(pt[1]).toFixed(1)}`)
            .join(" ") + " Z";
        const fill = isSelectedCountry ? "#EFE7D6" : "#F3ECE0";
        const stroke = isSelectedCountry ? "rgba(35, 27, 22, 0.28)" : "rgba(35, 27, 22, 0.10)";
        svgContent += `<path d="${pathD}" fill="${fill}" stroke="${stroke}" stroke-width="1.2" stroke-linejoin="round" />`;
        if (poly.label && poly.labelPos && isSelectedCountry) {
            const lx = lonToX(poly.labelPos[0]).toFixed(1);
            const ly = latToY(poly.labelPos[1]).toFixed(1);
            svgContent += `<text x="${lx}" y="${ly}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="9" letter-spacing="1.6" fill="rgba(106, 90, 79, 0.72)">${escapeHtml(poly.label)}</text>`;
        }
    });

    if (state.activeAtlasLayer === "wineries" && state.allRegions.length > 0) {
        const plottedDos = new Set(featuresToPlot.map(f => f.properties.appellation));
        state.allRegions.forEach(reg => {
            if (state.selectedCountry && reg.country !== state.selectedCountry) return;
            if (state.selectedAtlasWineType && !plottedDos.has(reg.appellation)) return;
            if (!Array.isArray(reg.coordinates) || reg.coordinates.length < 2) return;
            const rx = lonToX(reg.coordinates[0]).toFixed(1);
            const ry = latToY(reg.coordinates[1]).toFixed(1);
            const isDoActive = !state.selectedDo || state.selectedDo === reg.appellation;
            svgContent += `
                <g class="svg-region-halo cursor-pointer" data-do="${escapeHtml(reg.appellation)}" transform="translate(${rx}, ${ry})" opacity="${isDoActive ? "0.9" : "0.3"}">
                    <circle r="11" fill="rgba(156, 111, 56, 0.14)" stroke="rgba(156, 111, 56, 0.55)" stroke-width="1" stroke-dasharray="2 2" />
                    <title>${escapeHtml(reg.appellation)} (${escapeHtml(reg.country)} · ${reg.wine_count} vinos)</title>
                </g>
            `;
        });
    }

    const sortedFeatures = [...featuresToPlot].sort((a, b) => {
        const aReg = a.properties.feature_type === "region" ? 0 : 1;
        const bReg = b.properties.feature_type === "region" ? 0 : 1;
        return aReg - bReg;
    });

    sortedFeatures.forEach(feat => {
        const coords = feat.geometry.coordinates;
        const x = lonToX(coords[0]).toFixed(1);
        const y = latToY(coords[1]).toFixed(1);
        const isRegion = feat.properties.feature_type === "region";
        const isActive = state.activeAtlasFeature && state.activeAtlasFeature.id === feat.id;
        const r = isRegion ? 8 : (isActive ? 6.5 : 4.5);
        const fill = isRegion ? "#9C6F38" : "#6B1D28";
        const stroke = isActive ? "#231B16" : "#FAF6EE";
        const strokeW = isActive ? "2" : "1.2";
        const opacity = (!state.selectedDo || feat.properties.appellation === state.selectedDo) ? "1.0" : "0.28";
        svgContent += `
            <g class="svg-pin cursor-pointer" data-feat-id="${escapeHtml(feat.id)}" data-do="${escapeHtml(feat.properties.appellation)}" transform="translate(${x}, ${y})" opacity="${opacity}">
                <circle r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeW}" />
                <circle r="${isRegion ? 2.4 : 1.6}" fill="#FAF6EE" />
                <title>${escapeHtml(feat.properties.winery || feat.properties.name)} (${escapeHtml(feat.properties.appellation)} · ${escapeHtml(feat.properties.country || "")})</title>
            </g>
        `;
    });

    svgContent += `
            <g transform="translate(14, ${svgH - 22})">
                <circle cx="6" cy="0" r="4.5" fill="#6B1D28" stroke="#FAF6EE" stroke-width="1" />
                <text x="15" y="3" font-family="'JetBrains Mono', monospace" font-size="9" fill="#6A5A4F">Bodegas</text>
                <circle cx="78" cy="0" r="6" fill="#9C6F38" stroke="#FAF6EE" stroke-width="1" />
                <text x="89" y="3" font-family="'JetBrains Mono', monospace" font-size="9" fill="#6A5A4F">Regiones D.O.</text>
            </g>
        </svg>
    `;
    canvas.innerHTML = svgContent;

    const svgCounter = document.getElementById("svg-fallback-counter");
    if (svgCounter) {
        const wCount = featuresToPlot.filter(f => f.properties.feature_type === "winery").length;
        const rCount = new Set(featuresToPlot.map(f => f.properties.appellation)).size;
        svgCounter.textContent = wCount > 0 ? `${rCount} Regiones · ${wCount} Bodegas` : `${rCount} Regiones`;
    }

    canvas.querySelectorAll(".svg-pin").forEach(pin => {
        pin.addEventListener("click", () => {
            const fid = pin.getAttribute("data-feat-id");
            const found = featuresToPlot.find(f => f.id === fid);
            if (found) {
                selectAtlasFeature(found);
                highlightSvgMarkers(state.selectedDo);
            }
        });
    });

    canvas.querySelectorAll(".svg-region-halo").forEach(halo => {
        halo.addEventListener("click", () => {
            const doName = halo.getAttribute("data-do");
            const matchingDoBtn = Array.from(document.querySelectorAll("#do-pills-bar .do-pill")).find(b => b.getAttribute("data-do") === doName);
            if (doName) filterAtlasByDo(doName, matchingDoBtn);
        });
    });
}

export function highlightSvgMarkers(doName) {
    const canvas = document.getElementById("svg-map-canvas");
    if (!canvas) return;
    canvas.querySelectorAll(".svg-pin").forEach(pin => {
        const pinDo = pin.getAttribute("data-do");
        const fid = pin.getAttribute("data-feat-id");
        const isSelectedFeat = state.activeAtlasFeature && state.activeAtlasFeature.id === fid;
        const match = !doName || pinDo === doName;
        pin.setAttribute("opacity", match ? "1.0" : "0.28");
        const outerCircle = pin.querySelector("circle");
        if (outerCircle) {
            outerCircle.setAttribute("stroke", isSelectedFeat ? "#231B16" : "#FAF6EE");
            outerCircle.setAttribute("stroke-width", isSelectedFeat ? "2" : "1.2");
        }
    });
    canvas.querySelectorAll(".svg-region-halo").forEach(halo => {
        const haloDo = halo.getAttribute("data-do");
        halo.setAttribute("opacity", !doName || haloDo === doName ? "0.9" : "0.25");
    });
}

export function bridgeAtlasToCarte(feature) {
    const p = feature.properties;
    state.catalogCountryFilter = "";
    state.catalogDoFilter = p.appellation || "";
    state.catalogSearchQuery = "";
    state.catalogTypeFilter = state.selectedAtlasWineType || "";
    state.catalogPriceFilter = "";
    state.catalogCurrentPage = 1;
    state.highlightedCatalogWineId = p.feature_type === "winery" ? p.id : "";

    const countrySelect = document.getElementById("catalog-country-filter");
    const doSelect = document.getElementById("catalog-do-filter");
    const searchInput = document.getElementById("catalog-search-input");
    const priceSelect = document.getElementById("catalog-price-filter");
    if (countrySelect) countrySelect.value = "";
    state.actions.populateCatalogFilters();
    if (doSelect) doSelect.value = state.catalogDoFilter;
    if (searchInput) searchInput.value = "";
    if (priceSelect) priceSelect.value = "";

    state.actions.renderWineCatalog();
    state.actions.switchTab("carte", true);

    setTimeout(() => {
        const targetEl = state.highlightedCatalogWineId
            ? Array.from(document.querySelectorAll("[data-catalog-wine-id]"))
                .find(el => el.getAttribute("data-catalog-wine-id") === state.highlightedCatalogWineId)
            : document.getElementById("catalog-section");
        if (targetEl) targetEl.scrollIntoView({ behavior: "smooth", block: "center" });
    }, 120);

    showToast(`Filtrando La Carte por ${p.appellation}`);
}

export function bridgeAtlasToBodega(feature) {
    const p = feature.properties;
    let wineId = p.feature_type === "winery" ? p.id : "";
    if (!wineId) {
        const firstInDo = state.allWines.find(w => w.appellation === p.appellation);
        wineId = firstInDo ? firstInDo.id : (state.allWines[0] ? state.allWines[0].id : "");
    }
    const wine = state.allWines.find(w => w.id === wineId);
    const sel = document.getElementById("cellar-wine-select");
    const priceInput = document.getElementById("cellar-price-input");
    if (sel && wineId) {
        sel.value = wineId;
    }
    if (priceInput && wine) {
        priceInput.value = wine.price_eur.toFixed(2);
    }

    state.actions.switchTab("bodega", true);
    setTimeout(() => {
        document.getElementById("cellar-qty-input")?.focus();
    }, 100);

    showToast(`${wine ? wine.name : p.name} preseleccionado en Mi Bodega`);
}

export function bridgeWineToAtlas(wineId) {
    const wine = state.allWines.find(w => w.id === wineId);
    if (!wine) return;

    state.selectedDo = wine.appellation;
    state.actions.switchTab("atlas", true);

    const doBtn = Array.from(document.querySelectorAll("#do-pills-bar .do-pill"))
        .find(b => b.getAttribute("data-do") === wine.appellation);
    document.querySelectorAll("#do-pills-bar .do-pill").forEach(b => b.classList.remove("is-active"));
    if (doBtn) doBtn.classList.add("is-active");
    document.getElementById("atlas-selected-do-label").textContent = wine.appellation;

    const feat = state.atlasFeatures.find(f => f.id === wine.id) || {
        id: wine.id,
        geometry: { coordinates: [wine.longitude, wine.latitude] },
        properties: {
            ...wine,
            feature_type: "winery",
            soil: wine.soil_type,
            signature_grape: "Varietal de la D.O.",
            autonomous_community: wine.country || "España"
        }
    };
    selectAtlasFeature(feat);
    if (state.activeBasemapId === "svg-offline") {
        initSvgFallbackAtlas();
    }
    setTimeout(() => {
        if (state.atlasMap) {
            state.atlasMap.invalidateSize();
            state.atlasMap.setView([wine.latitude, wine.longitude], 8, { animate: true });
        }
    }, 90);
    showToast(`Mostrando ${wine.winery} en el Atlas de Terroirs`);
}
