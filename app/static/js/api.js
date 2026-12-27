/** Shared state, constants, formatting helpers, and toast/error utilities. */

export const VALID_TABS = ["atlas", "carte", "veladas", "bodega"];

export const EUROPE_DEFAULT_VIEW = {
    center: [44.2, 4.5],
    zoom: 4.25,
    bounds: [[36.0, -9.5], [52.0, 18.5]]
};

export const COUNTRY_BOUNDS = {
    "": [[36.0, -9.5], [52.0, 18.5]],
    "España": [[36.0, -9.5], [43.5, 3.2]],
    "Francia": [[42.3, -2.5], [50.2, 8.2]],
    "Italia": [[36.6, 7.0], [47.0, 18.5]],
    "Inglaterra": [[50.4, -2.2], [51.8, 1.8]]
};

export const BASEMAP_PROVIDERS = {
    "osm-editorial": {
        url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        options: {
            maxZoom: 18,
            className: "vinum-editorial-tiles",
            attribution: "&copy; OpenStreetMap contributors"
        },
        nextFallback: "ign-espana"
    },
    "ign-espana": {
        url: "https://www.ign.es/wmts/ign-base?layer=IGNBaseTodo&style=default&tilematrixset=GoogleMapsCompatible&Service=WMTS&Request=GetTile&Version=1.0.0&Format=image/jpeg&TileMatrix={z}&TileCol={x}&TileRow={y}",
        options: {
            maxZoom: 18,
            attribution: "&copy; Instituto Geográfico Nacional de España (CC-BY 4.0)"
        },
        nextFallback: "svg-offline"
    }
};

export const CANONICAL_CATEGORIES = [
    "Entrantes y Cuchara",
    "Ensaladas y Huerta",
    "Tapas y Pintxos",
    "Embutidos y Quesos",
    "Pescados y Mariscos",
    "Arroces",
    "Pasta",
    "Carnes y Caza",
    "Postres y Dulces",
    "Platos Vegetarianos y Setas"
];

export const state = {
    activeTab: "atlas",
    allDishes: [],
    allWines: [],
    allRegions: [],
    cellarItems: [],
    cellarAnalytics: null,
    atlasFeatures: [],

    selectedDishId: "chuleton-brasa",
    selectedCountry: "",
    selectedAtlasWineType: "",
    selectedDo: "",
    activeAtlasLayer: "wineries",
    activeAtlasFeature: null,
    preferredType: null,
    preferredCountry: null,
    currentPairingRec: null,

    radarChartInstance: null,
    radarChart: null,
    progressionChart: null,

    leafletMap: null,
    atlasMap: null,
    activeTileLayer: null,
    activeBasemapId: "osm-editorial",
    consecutiveTileErrors: 0,
    maxConsecutiveTileErrors: 4,
    mapMarkers: [],
    atlasNeedsInitialCenter: false,

    expandedCategory: null,
    selectedOccasion: "Cena Romántica",
    plannerPreferredAppellation: "",
    plannerForcedWineId: "",
    plannerForcedWineCourseIdx: "",
    plannerForcedWineQuery: "",
    catalogSearchQuery: "",
    catalogCountryFilter: "",
    catalogDoFilter: "",
    catalogTypeFilter: "",
    catalogPriceFilter: "",
    catalogSortOrder: "price-asc",
    catalogGroupMode: "none",
    catalogViewMode: "cards",
    catalogPageSize: 12,
    catalogCurrentPage: 1,
    catalogExpandedGroups: new Set(),
    highlightedCatalogWineId: "",
    cellarSearchQuery: "",
    cellarWindowFilter: "all",
    cellarDraftRatings: {},
    cellarDraftNotes: {},
    selectedMatchedWineId: "",
    selectedMatchedWineName: "",
    selectedMatchedWinePrice: 0,
    labelScanPreviewUrl: null,
    activeTriadBridgeBottle: null,
    printFitOnePage: false,
    printIncludeCurve: true,
    lastGeneratedMenuPlan: null,

    actions: {
        switchTab: () => {},
        fetchRecommendation: async () => {},
        populateCatalogFilters: () => {},
        renderWineCatalog: () => {},
        quickAddWineToCellar: async () => {},
        bridgeWineToAtlas: () => {},
        bridgePairingToVeladas: () => {},
        bridgeBottleToVeladas: () => {},
        openAddWineModal: () => {},
        generateMenuPlan: async () => {},
        populatePlannerWineFilters: () => {},
        loadAtlasLayer: async () => {},
        populateCellarWineSelect: () => {},
        populateKnownWineriesDatalist: () => {},
        recalculatePrintOnePageScale: () => 1,
        fitAtlasToCurrentScope: () => {}
    }
};

export function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

export function getCategoryForDish(dish) {
    if (!dish || !dish.category) return "Entrantes y Cuchara";
    const cat = dish.category.trim();
    if (cat === "Carnes" || cat === "Caza" || cat.includes("Carne")) return "Carnes y Caza";
    if (cat.includes("Entrante") || cat.includes("Cuchara")) return "Entrantes y Cuchara";
    if (cat.includes("Ensalada") || cat.includes("Huerta")) return "Ensaladas y Huerta";
    if (cat.includes("Tapa") || cat.includes("Pintxo")) return "Tapas y Pintxos";
    if (cat.includes("Embutido") || cat.includes("Queso")) return "Embutidos y Quesos";
    if (cat.includes("Pescado") || cat.includes("Marisco")) return "Pescados y Mariscos";
    if (cat.includes("Arroz") || cat.includes("Arroces")) return "Arroces";
    if (cat.includes("Pasta")) return "Pasta";
    if (cat.includes("Postre") || cat.includes("Dulce")) return "Postres y Dulces";
    if (cat.includes("Vegetariano") || cat.includes("Seta")) return "Platos Vegetarianos y Setas";
    return cat;
}

export function translateWineType(t) {
    const map = {
        Red: "Tinto",
        White: "Blanco",
        Sparkling: "Espumoso",
        Fortified: "Generoso",
        Rose: "Rosado",
        Vermouth: "Vermut"
    };
    return map[t] || t;
}

export function showError(msg) {
    const banner = document.getElementById("error-banner");
    const msgEl = document.getElementById("error-message");
    if (msgEl) msgEl.textContent = msg;
    if (banner) banner.classList.remove("hidden");
}

export function hideError() {
    const banner = document.getElementById("error-banner");
    if (banner) banner.classList.add("hidden");
}

export function showToast(message, options = {}) {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    const variant = options.variant || "success";
    const accentClass = variant === "warning" ? "border-brass bg-[#FAF6EE]" : "border-bordeaux/35 bg-[#FAF6EE]";
    const dotColor = variant === "warning" ? "bg-brass" : "bg-bordeaux";

    toast.className = `toast-item pointer-events-auto border ${accentClass} rounded shadow-md px-4 py-3 flex items-start justify-between gap-3 text-xs text-espresso`;

    const bodyWrap = document.createElement("div");
    bodyWrap.className = "flex items-start gap-2.5 flex-1";

    const dot = document.createElement("span");
    dot.className = `mt-1 w-2 h-2 rounded-full ${dotColor} shrink-0`;
    bodyWrap.appendChild(dot);

    const textCol = document.createElement("div");
    textCol.className = "space-y-1";

    const msgEl = document.createElement("p");
    msgEl.className = "font-sans text-xs text-espresso leading-snug";
    msgEl.textContent = message;
    textCol.appendChild(msgEl);

    if (options.actionLabel && typeof options.onAction === "function") {
        const actionBtn = document.createElement("button");
        actionBtn.type = "button";
        actionBtn.className = "font-mono text-[11px] text-bordeaux underline underline-offset-4 hover:text-espresso cursor-pointer";
        actionBtn.textContent = options.actionLabel;
        actionBtn.addEventListener("click", () => {
            options.onAction();
            toast.remove();
        });
        textCol.appendChild(actionBtn);
    }

    bodyWrap.appendChild(textCol);
    toast.appendChild(bodyWrap);

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", "Cerrar notificación");
    closeBtn.className = "text-walnut hover:text-espresso font-mono text-xs px-1 cursor-pointer";
    closeBtn.innerHTML = "&times;";
    closeBtn.addEventListener("click", () => toast.remove());
    toast.appendChild(closeBtn);

    container.appendChild(toast);

    setTimeout(() => {
        if (toast.isConnected) toast.remove();
    }, options.durationMs || 4200);
}

export function updateCatalogGlobalKpis() {
    const winesEl = document.getElementById("kpi-wines-count");
    const regionsEl = document.getElementById("kpi-regions-count");
    const badgeEl = document.getElementById("atlas-status-badge");
    if (winesEl) winesEl.textContent = `${state.allWines.length} Vinos`;
    if (regionsEl) regionsEl.textContent = `${state.allRegions.length} D.O.`;
    if (badgeEl && !state.selectedCountry && !state.selectedAtlasWineType) {
        badgeEl.textContent = `${state.allRegions.length} Regiones · ${state.allWines.length} Bodegas`;
    }
}
