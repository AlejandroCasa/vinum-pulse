/** Bootstrap entrypoint, 4-Tab SPA Router, Keyboard Nav & Event Wiring. */

import {
    VALID_TABS,
    getCategoryForDish,
    hideError,
    showError,
    showToast,
    state,
    updateCatalogGlobalKpis
} from "./api.js";
import {
    bridgeAtlasToBodega,
    bridgeAtlasToCarte,
    bridgeWineToAtlas,
    filterAtlasByCountry,
    filterAtlasByWineType,
    fitAtlasToCurrentScope,
    initAtlas,
    loadAtlasLayer,
    populateAtlasDishSelect,
    switchBasemapProvider,
    updateAtlasRadar
} from "./atlas.js";
import {
    closeTriadDinnerBridge,
    exportCellarBackup,
    handleCellarFormSubmit,
    importCellarBackup,
    loadCellar,
    populateCellarWineSelect,
    postCellarAddition,
    quickAddWineToCellar,
    renderCellar,
    setCellarWindowFilter
} from "./bodega.js";
import {
    fetchRecommendation,
    populateCatalogFilters,
    renderActiveDishChip,
    renderDishes,
    renderWineCatalog,
    resetCatalogFilters,
    toggleTastingNotes
} from "./carte.js";
import {
    addCurrentMenuTrioToCellar,
    addPlannerCourse,
    bridgeBottleToVeladas,
    bridgePairingToVeladas,
    generateMenuPlan,
    populatePlannerForcedWineSelect,
    populatePlannerSelects,
    populatePlannerWineFilters,
    printMenuCard,
    recalculatePrintOnePageScale,
    resetPlannerWineFilters,
    syncPlannerForcedCourseOptions,
    syncPrintLayoutOptions
} from "./veladas.js";
import { wireLabelScannerEvents } from "./label-scanner.js";
import {
    closeAddWineModal,
    handleCreateWineSubmit,
    openAddWineModal,
    populateKnownWineriesDatalist,
    updateNewWineWineryHint
} from "./wine-catalog-form.js";

export function resolveTabFromHash(hashValue) {
    const cleaned = (hashValue || "").replace(/^#/, "").trim().toLowerCase();
    return VALID_TABS.includes(cleaned) ? cleaned : "atlas";
}

export function switchTab(tabId, updateHash = true) {
    const targetTab = VALID_TABS.includes(tabId) ? tabId : "atlas";
    state.activeTab = targetTab;

    document.querySelectorAll('#workspace-tablist [role="tab"]').forEach(btn => {
        const isTarget = btn.getAttribute("data-tab") === targetTab;
        btn.setAttribute("aria-selected", isTarget ? "true" : "false");
        btn.setAttribute("tabindex", isTarget ? "0" : "-1");
        btn.classList.toggle("is-active", isTarget);
        btn.classList.toggle("text-walnut", !isTarget);
    });

    VALID_TABS.forEach(id => {
        const panel = document.getElementById(`panel-${id}`);
        if (panel) {
            panel.classList.toggle("hidden", id !== targetTab);
        }
    });

    if (updateHash) {
        const desiredHash = `#${targetTab}`;
        if (window.location.hash !== desiredHash) {
            window.location.hash = desiredHash;
        }
    }

    if (targetTab === "atlas") {
        setTimeout(() => {
            if (state.atlasMap) {
                state.atlasMap.invalidateSize();
                if (state.atlasNeedsInitialCenter) {
                    fitAtlasToCurrentScope(false);
                    state.atlasNeedsInitialCenter = false;
                }
            }
            if (state.radarChart) state.radarChart.resize();
        }, 60);
    } else if (targetTab === "carte") {
        setTimeout(() => {
            if (state.radarChartInstance) state.radarChartInstance.resize();
        }, 60);
    } else if (targetTab === "veladas") {
        setTimeout(() => {
            if (state.progressionChart) state.progressionChart.resize();
            if (state.printFitOnePage) recalculatePrintOnePageScale();
        }, 60);
    }
}

export function setupTabKeyboardNavigation() {
    const tablist = document.getElementById("workspace-tablist");
    if (!tablist) return;
    tablist.querySelectorAll('[role="tab"]').forEach((tab, idx, tabs) => {
        tab.addEventListener("click", () => {
            switchTab(tab.getAttribute("data-tab"), true);
        });
        tab.addEventListener("keydown", (e) => {
            let nextIdx = idx;
            if (e.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
            else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
            else if (e.key === "Home") nextIdx = 0;
            else if (e.key === "End") nextIdx = tabs.length - 1;
            else return;
            e.preventDefault();
            const nextTab = tabs[nextIdx];
            nextTab.focus();
            switchTab(nextTab.getAttribute("data-tab"), true);
        });
    });
}

function wireCrossModuleActions() {
    state.actions.switchTab = switchTab;
    state.actions.fetchRecommendation = fetchRecommendation;
    state.actions.populateCatalogFilters = populateCatalogFilters;
    state.actions.renderWineCatalog = renderWineCatalog;
    state.actions.quickAddWineToCellar = quickAddWineToCellar;
    state.actions.postCellarAddition = postCellarAddition;
    state.actions.loadCellar = loadCellar;
    state.actions.bridgeWineToAtlas = bridgeWineToAtlas;
    state.actions.bridgePairingToVeladas = bridgePairingToVeladas;
    state.actions.bridgeBottleToVeladas = bridgeBottleToVeladas;
    state.actions.openAddWineModal = openAddWineModal;
    state.actions.generateMenuPlan = generateMenuPlan;
    state.actions.populatePlannerWineFilters = populatePlannerWineFilters;
    state.actions.loadAtlasLayer = loadAtlasLayer;
    state.actions.populateCellarWineSelect = populateCellarWineSelect;
    state.actions.populateKnownWineriesDatalist = populateKnownWineriesDatalist;
    state.actions.recalculatePrintOnePageScale = recalculatePrintOnePageScale;
    state.actions.fitAtlasToCurrentScope = fitAtlasToCurrentScope;
    state.actions.updateAtlasRadar = updateAtlasRadar;
}

function exposeGlobalHandlers() {
    window.switchTab = switchTab;
    window.hideError = hideError;
    window.openAddWineModal = openAddWineModal;
    window.closeAddWineModal = closeAddWineModal;
    window.printMenuCard = printMenuCard;
    window.resetCatalogFilters = resetCatalogFilters;
}

export function setupEventListeners() {
    const slider = document.getElementById("budget-slider");
    const valLabel = document.getElementById("budget-value");
    slider?.addEventListener("input", (e) => {
        if (valLabel) valLabel.textContent = `${e.target.value} €`;
    });
    slider?.addEventListener("change", () => fetchRecommendation());

    const activeClasses = ["border-bordeaux", "text-bordeaux", "font-medium"];
    const idleClasses = ["border-transparent", "text-walnut"];

    document.querySelectorAll(".style-tab").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".style-tab").forEach(b => {
                b.classList.remove(...activeClasses);
                b.classList.add(...idleClasses);
            });
            btn.classList.add(...activeClasses);
            btn.classList.remove(...idleClasses);
            state.preferredType = btn.getAttribute("data-type") || null;
            fetchRecommendation();
        });
    });

    document.querySelectorAll(".pairing-country-tab").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".pairing-country-tab").forEach(b => {
                b.classList.remove(...activeClasses);
                b.classList.add(...idleClasses);
            });
            btn.classList.add(...activeClasses);
            btn.classList.remove(...idleClasses);
            state.preferredCountry = btn.getAttribute("data-country") || null;
            fetchRecommendation();
        });
    });

    document.getElementById("btn-expand-carte")?.addEventListener("click", () => {
        const cur = state.allDishes.find(d => d.id === state.selectedDishId);
        const cat = getCategoryForDish(cur);
        state.expandedCategory = (state.expandedCategory === cat) ? null : cat;
        renderDishes();
    });

    document.getElementById("btn-toggle-tasting-notes")?.addEventListener("click", toggleTastingNotes);

    document.querySelectorAll(".atlas-layer-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const layer = btn.getAttribute("data-layer") || "wineries";
            if (layer === state.activeAtlasLayer) return;
            state.activeAtlasLayer = layer;
            document.querySelectorAll(".atlas-layer-btn").forEach(b => {
                b.classList.toggle("is-active", b === btn);
                b.classList.toggle("text-walnut", b !== btn);
            });
            loadAtlasLayer(layer);
        });
    });

    document.querySelectorAll(".atlas-basemap-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const providerId = btn.getAttribute("data-basemap") || "osm-editorial";
            switchBasemapProvider(providerId);
        });
    });

    document.getElementById("btn-sync-radar")?.addEventListener("click", () => {
        if (state.activeAtlasFeature) {
            updateAtlasRadar(state.activeAtlasFeature);
            document.getElementById("atlas-radar-panel")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
            showToast(`Perfil 5D de ${state.activeAtlasFeature.properties.name} proyectado en el Radar`);
        }
    });

    document.getElementById("atlas-radar-dish-select")?.addEventListener("change", () => {
        if (state.activeAtlasFeature) updateAtlasRadar(state.activeAtlasFeature);
    });

    document.getElementById("btn-atlas-to-carte")?.addEventListener("click", () => {
        if (state.activeAtlasFeature) bridgeAtlasToCarte(state.activeAtlasFeature);
    });

    document.getElementById("btn-atlas-to-bodega")?.addEventListener("click", () => {
        if (state.activeAtlasFeature) bridgeAtlasToBodega(state.activeAtlasFeature);
    });

    document.getElementById("btn-pairing-add-cellar")?.addEventListener("click", () => {
        if (state.currentPairingRec && state.currentPairingRec.primary_wine) {
            quickAddWineToCellar(state.currentPairingRec.primary_wine.id, "La Carte");
        }
    });

    document.getElementById("btn-pairing-plan-velada")?.addEventListener("click", () => {
        bridgePairingToVeladas();
    });

    document.getElementById("btn-pairing-view-atlas")?.addEventListener("click", () => {
        if (state.currentPairingRec && state.currentPairingRec.primary_wine) {
            bridgeWineToAtlas(state.currentPairingRec.primary_wine.id);
        }
    });

    document.querySelectorAll(".country-pill").forEach(btn => {
        btn.addEventListener("click", () => {
            const country = btn.getAttribute("data-country") || "";
            filterAtlasByCountry(country, btn);
        });
    });

    document.querySelectorAll(".atlas-type-pill").forEach(btn => {
        btn.addEventListener("click", () => {
            const wineType = btn.getAttribute("data-wine-type") || "";
            filterAtlasByWineType(wineType, btn);
        });
    });

    document.getElementById("catalog-search-input")?.addEventListener("input", (e) => {
        state.catalogSearchQuery = e.target.value.trim();
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.getElementById("catalog-country-filter")?.addEventListener("change", (e) => {
        state.catalogCountryFilter = e.target.value;
        state.catalogDoFilter = "";
        state.catalogCurrentPage = 1;
        populateCatalogFilters();
        renderWineCatalog();
    });
    document.getElementById("catalog-do-filter")?.addEventListener("change", (e) => {
        state.catalogDoFilter = e.target.value;
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.getElementById("catalog-price-filter")?.addEventListener("change", (e) => {
        state.catalogPriceFilter = e.target.value;
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.getElementById("catalog-sort-select")?.addEventListener("change", (e) => {
        state.catalogSortOrder = e.target.value;
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.getElementById("catalog-group-select")?.addEventListener("change", (e) => {
        state.catalogGroupMode = e.target.value;
        state.catalogExpandedGroups.clear();
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.getElementById("catalog-page-size")?.addEventListener("change", (e) => {
        state.catalogPageSize = parseInt(e.target.value, 10) || 12;
        state.catalogCurrentPage = 1;
        renderWineCatalog();
    });
    document.querySelectorAll(".catalog-view-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            state.catalogViewMode = btn.getAttribute("data-view") || "cards";
            document.querySelectorAll(".catalog-view-btn").forEach(b => {
                const isMatch = b === btn;
                b.classList.toggle("is-active", isMatch);
                b.classList.toggle("text-walnut", !isMatch);
            });
            renderWineCatalog();
        });
    });
    document.getElementById("btn-catalog-expand-all")?.addEventListener("click", () => {
        document.querySelectorAll(".catalog-group-section").forEach(sec => {
            const key = sec.getAttribute("data-group-key");
            if (key) state.catalogExpandedGroups.add(key);
        });
        renderWineCatalog();
    });
    document.getElementById("btn-catalog-collapse-all")?.addEventListener("click", () => {
        state.catalogExpandedGroups.clear();
        state.catalogExpandedGroups.add("__NONE__");
        renderWineCatalog();
    });
    document.getElementById("btn-catalog-reset")?.addEventListener("click", () => {
        resetCatalogFilters();
    });

    document.querySelectorAll(".occasion-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".occasion-btn").forEach(b => {
                b.classList.remove("is-active", "border-bordeaux", "bg-butter/90");
                b.classList.add("border-espresso/12", "bg-cream");
            });
            btn.classList.add("is-active", "border-bordeaux", "bg-butter/90");
            btn.classList.remove("border-espresso/12", "bg-cream");
            state.selectedOccasion = btn.getAttribute("data-occasion");
            document.getElementById("selected-occasion-label").textContent = state.selectedOccasion;
            document.getElementById("print-card-title").textContent = state.selectedOccasion;
            generateMenuPlan();
        });
    });

    const planSlider = document.getElementById("plan-budget-slider");
    const planValLabel = document.getElementById("plan-budget-value");
    if (planSlider && planValLabel) {
        planSlider.addEventListener("input", (e) => {
            planValLabel.textContent = `${e.target.value} €`;
        });
        planSlider.addEventListener("change", () => generateMenuPlan());
    }

    document.getElementById("btn-add-course")?.addEventListener("click", () => addPlannerCourse());
    document.getElementById("btn-generate-menu-plan")?.addEventListener("click", () => generateMenuPlan());

    document.getElementById("plan-region-filter")?.addEventListener("change", (e) => {
        state.plannerPreferredAppellation = e.target.value;
        populatePlannerForcedWineSelect();
        generateMenuPlan();
    });
    document.getElementById("plan-forced-wine-search")?.addEventListener("input", (e) => {
        state.plannerForcedWineQuery = e.target.value;
        populatePlannerForcedWineSelect();
    });
    document.getElementById("plan-forced-wine-select")?.addEventListener("change", (e) => {
        state.plannerForcedWineId = e.target.value;
        if (!state.plannerForcedWineId) {
            state.plannerForcedWineCourseIdx = "";
        }
        syncPlannerForcedCourseOptions();
        populatePlannerForcedWineSelect();
        generateMenuPlan();
    });
    document.getElementById("plan-forced-wine-course")?.addEventListener("change", (e) => {
        state.plannerForcedWineCourseIdx = e.target.value;
        generateMenuPlan();
    });
    document.getElementById("btn-plan-reset-filters")?.addEventListener("click", () => {
        resetPlannerWineFilters();
    });

    document.getElementById("btn-add-trio-cellar")?.addEventListener("click", async () => {
        await addCurrentMenuTrioToCellar();
    });

    document.getElementById("toggle-print-fit-one-page")?.addEventListener("change", (e) => {
        state.printFitOnePage = Boolean(e.target.checked);
        syncPrintLayoutOptions();
    });
    document.getElementById("toggle-print-include-curve")?.addEventListener("change", (e) => {
        state.printIncludeCurve = Boolean(e.target.checked);
        syncPrintLayoutOptions();
    });
    window.addEventListener("beforeprint", () => syncPrintLayoutOptions());
    window.addEventListener("resize", () => {
        if (state.printFitOnePage) recalculatePrintOnePageScale();
    });

    document.getElementById("cellar-wine-select")?.addEventListener("change", (e) => {
        const w = state.allWines.find(x => x.id === e.target.value);
        if (w) {
            const priceInput = document.getElementById("cellar-price-input");
            if (priceInput) priceInput.value = w.price_eur.toFixed(2);
        }
    });

    document.getElementById("cellar-add-form")?.addEventListener("submit", async (e) => {
        e.preventDefault();
        await handleCellarFormSubmit();
    });

    document.getElementById("cellar-search-input")?.addEventListener("input", (e) => {
        state.cellarSearchQuery = e.target.value.trim().toLowerCase();
        renderCellar();
    });

    document.querySelectorAll(".cellar-filter-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            setCellarWindowFilter(btn.getAttribute("data-window") || "all");
        });
    });

    document.querySelectorAll("#cellar-alert-quick-pills [data-alert-window]").forEach(btn => {
        btn.addEventListener("click", () => {
            const target = btn.getAttribute("data-alert-window") || "all";
            setCellarWindowFilter(state.cellarWindowFilter === target ? "all" : target);
        });
    });

    document.getElementById("btn-cellar-export-json")?.addEventListener("click", () => exportCellarBackup("json"));
    document.getElementById("btn-cellar-export-csv")?.addEventListener("click", () => exportCellarBackup("csv"));
    const importInput = document.getElementById("cellar-import-file");
    document.getElementById("btn-cellar-import-backup")?.addEventListener("click", () => importInput?.click());
    importInput?.addEventListener("change", async (e) => {
        const file = e.target.files?.[0];
        if (file) {
            await importCellarBackup(file);
            e.target.value = "";
        }
    });

    document.getElementById("btn-open-add-wine-modal")?.addEventListener("click", () => openAddWineModal());
    document.getElementById("btn-bodega-scan-label")?.addEventListener("click", () => openAddWineModal({ focusScanner: true, defaultAddToCellar: true }));
    document.getElementById("btn-close-triad-bridge")?.addEventListener("click", closeTriadDinnerBridge);
    document.getElementById("btn-triad-open-veladas")?.addEventListener("click", () => {
        const info = state.activeTriadBridgeBottle;
        if (info && info.wine_id) {
            bridgeBottleToVeladas(info.wine_id, info.suggested_dish_id || null);
        }
    });
    wireLabelScannerEvents();
    document.getElementById("btn-close-add-wine-modal")?.addEventListener("click", closeAddWineModal);
    document.getElementById("btn-cancel-add-wine")?.addEventListener("click", closeAddWineModal);
    document.getElementById("add-wine-modal")?.addEventListener("click", (e) => {
        if (e.target && e.target.id === "add-wine-modal") closeAddWineModal();
    });
    document.addEventListener("keydown", (e) => {
        const modal = document.getElementById("add-wine-modal");
        if (e.key === "Escape" && modal && !modal.classList.contains("hidden")) {
            closeAddWineModal();
        }
    });
    document.getElementById("new-wine-winery")?.addEventListener("input", updateNewWineWineryHint);
    document.getElementById("add-wine-form")?.addEventListener("submit", async (e) => {
        e.preventDefault();
        await handleCreateWineSubmit();
    });
}

export async function init() {
    wireCrossModuleActions();
    exposeGlobalHandlers();
    setupTabKeyboardNavigation();
    window.addEventListener("hashchange", () => {
        switchTab(resolveTabFromHash(window.location.hash), false);
    });

    const initialTab = resolveTabFromHash(window.location.hash);
    switchTab(initialTab, false);

    try {
        const [resDishes, resWines, resRegions] = await Promise.all([
            fetch("/api/v1/dishes?limit=500"),
            fetch("/api/v1/wines?limit=500"),
            fetch("/api/v1/regions")
        ]);
        state.allDishes = await resDishes.json();
        state.allWines = await resWines.json();
        state.allRegions = await resRegions.json();

        updateCatalogGlobalKpis();
        populateAtlasDishSelect();
        populateCatalogFilters();
        renderWineCatalog();

        renderActiveDishChip();
        renderDishes();
        setupEventListeners();
        fetchRecommendation();

        populatePlannerSelects();
        populatePlannerWineFilters();
        generateMenuPlan();

        populateCellarWineSelect();
        populateKnownWineriesDatalist();
        await loadCellar();
        await initAtlas();
    } catch (err) {
        showError("No se pudo inicializar la aplicación.");
        console.error("Error al inicializar:", err);
    }
}

window.addEventListener("DOMContentLoaded", init);
