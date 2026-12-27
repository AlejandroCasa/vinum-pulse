/** Alta Manual de Vinos en el Catálogo Global (#add-wine-modal). */

import { escapeHtml, showToast, state, updateCatalogGlobalKpis } from "./api.js";
import {
    resetLabelScannerState,
    syncAddWineCellarFieldsVisibility
} from "./label-scanner.js";

export function populateKnownWineriesDatalist() {
    const wineriesEl = document.getElementById("known-wineries-datalist");
    const appEl = document.getElementById("known-appellations-datalist");
    if (wineriesEl) {
        const wineries = [...new Set(state.allWines.map(w => w.winery).filter(Boolean))].sort();
        wineriesEl.innerHTML = wineries.map(w => `<option value="${escapeHtml(w)}"></option>`).join("");
    }
    if (appEl) {
        const apps = [...new Set(state.allRegions.map(r => r.appellation).filter(Boolean))].sort();
        appEl.innerHTML = apps.map(a => `<option value="${escapeHtml(a)}"></option>`).join("");
    }
}

export function updateNewWineWineryHint() {
    const wineryVal = (document.getElementById("new-wine-winery")?.value || "").trim().toLowerCase();
    const hintEl = document.getElementById("new-wine-winery-hint");
    if (!hintEl) return;
    const match = wineryVal ? state.allWines.find(w => (w.winery || "").trim().toLowerCase() === wineryVal) : null;
    if (match) {
        hintEl.textContent = `Bodega reconocida (${match.appellation}, ${match.country}): se heredará su terroir automáticamente.`;
        hintEl.className = "text-[11px] font-mono text-sage font-medium";
    } else {
        hintEl.textContent = "Si la bodega es nueva en el catálogo, indica al menos la Denominación / D.O. o el País.";
        hintEl.className = "text-[11px] font-mono text-walnut/90";
    }
}

export function openAddWineModal(options = {}) {
    const modal = document.getElementById("add-wine-modal");
    const errEl = document.getElementById("add-wine-error");
    const chk = document.getElementById("new-wine-add-to-cellar");
    if (errEl) errEl.classList.add("hidden");
    resetLabelScannerState();
    if (chk) chk.checked = Boolean(options.defaultAddToCellar || state.activeTab === "bodega");
    syncAddWineCellarFieldsVisibility();
    populateKnownWineriesDatalist();
    updateNewWineWineryHint();
    if (modal) {
        modal.classList.remove("hidden");
        const focusId = options.focusScanner ? "btn-scan-label-upload" : "new-wine-name";
        setTimeout(() => document.getElementById(focusId)?.focus(), 40);
    }
}

export function closeAddWineModal() {
    resetLabelScannerState();
    const modal = document.getElementById("add-wine-modal");
    if (modal) modal.classList.add("hidden");
}

function getModalCellarOptions() {
    const chk = document.getElementById("new-wine-add-to-cellar");
    const qty = Math.max(1, parseInt(document.getElementById("new-wine-cellar-qty")?.value || "1", 10));
    const location = (document.getElementById("new-wine-cellar-location")?.value || "Bodega Principal").trim() || "Bodega Principal";
    return {
        addToCellar: Boolean(chk && chk.checked),
        quantity: qty,
        location
    };
}

async function addMatchedWineFromModal(submitBtn, errEl) {
    const { quantity, location } = getModalCellarOptions();
    if (submitBtn) submitBtn.disabled = true;
    try {
        const added = await state.actions.postCellarAddition(
            state.selectedMatchedWineId,
            quantity,
            state.selectedMatchedWinePrice || 0,
            location,
            "Añadido desde escáner de etiqueta",
            true
        );
        if (added) {
            document.getElementById("add-wine-form")?.reset();
            closeAddWineModal();
        }
    } catch (err) {
        console.error("Error adding matched wine:", err);
        if (errEl) {
            errEl.textContent = "Error al añadir la botella seleccionada a Mi Bodega.";
            errEl.classList.remove("hidden");
        }
    } finally {
        if (submitBtn) submitBtn.disabled = false;
    }
}

export async function handleCreateWineSubmit() {
    const errEl = document.getElementById("add-wine-error");
    const submitBtn = document.getElementById("btn-submit-add-wine");
    if (errEl) errEl.classList.add("hidden");

    if (state.selectedMatchedWineId) {
        await addMatchedWineFromModal(submitBtn, errEl);
        return;
    }

    const name = (document.getElementById("new-wine-name")?.value || "").trim();
    const vintage = parseInt(document.getElementById("new-wine-vintage")?.value || "2020", 10);
    const winery = (document.getElementById("new-wine-winery")?.value || "").trim();
    const appellation = (document.getElementById("new-wine-appellation")?.value || "").trim() || null;
    const country = (document.getElementById("new-wine-country")?.value || "").trim() || null;
    const wineType = (document.getElementById("new-wine-type")?.value || "").trim() || null;
    const rawPrice = document.getElementById("new-wine-price")?.value;
    const priceEur = rawPrice ? parseFloat(rawPrice) : null;
    const tagline = (document.getElementById("new-wine-tagline")?.value || "").trim() || null;
    const tastingNotes = (document.getElementById("new-wine-notes")?.value || "").trim() || null;
    const cellarOpts = getModalCellarOptions();

    if (!name || !winery) return;
    if (submitBtn) submitBtn.disabled = true;

    try {
        const res = await fetch("/api/v1/wines", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                name,
                vintage,
                winery,
                appellation,
                country,
                wine_type: wineType,
                price_eur: priceEur,
                tagline,
                tasting_notes: tastingNotes
            })
        });
        const body = await res.json();
        if (!res.ok) {
            if (errEl) {
                errEl.textContent = body.detail || "No se pudo registrar el vino. Verifica D.O. o país.";
                errEl.classList.remove("hidden");
            }
            return;
        }

        const [resWines, resRegions] = await Promise.all([
            fetch("/api/v1/wines?limit=500"),
            fetch("/api/v1/regions")
        ]);
        if (resWines.ok) state.allWines = await resWines.json();
        if (resRegions.ok) state.allRegions = await resRegions.json();

        state.highlightedCatalogWineId = body.id;
        updateCatalogGlobalKpis();
        state.actions.populateCatalogFilters();
        state.actions.renderWineCatalog();
        state.actions.populateCellarWineSelect();
        state.actions.populatePlannerWineFilters();
        populateKnownWineriesDatalist();
        const refreshJobs = [
            state.actions.fetchRecommendation(),
            state.actions.generateMenuPlan(),
            state.actions.loadAtlasLayer(state.activeAtlasLayer)
        ];
        if (cellarOpts.addToCellar) {
            refreshJobs.push(
                state.actions.postCellarAddition(
                    body.id,
                    cellarOpts.quantity,
                    body.price_eur || 0,
                    cellarOpts.location,
                    "Alta desde formulario / escáner",
                    false
                )
            );
        }
        await Promise.all(refreshJobs);

        document.getElementById("add-wine-form")?.reset();
        const vInput = document.getElementById("new-wine-vintage");
        if (vInput) vInput.value = "2020";
        closeAddWineModal();
        showToast(
            cellarOpts.addToCellar
                ? `${body.name} (${body.vintage}) creado y añadido (+${cellarOpts.quantity}) a Mi Bodega`
                : `${body.name} (${body.vintage}) añadido al catálogo y analizado en 5D`
        );
    } catch (err) {
        console.error("Error creating wine:", err);
        if (errEl) {
            errEl.textContent = "Error de conexión al registrar el nuevo vino.";
            errEl.classList.remove("hidden");
        }
    } finally {
        if (submitBtn) submitBtn.disabled = false;
    }
}
