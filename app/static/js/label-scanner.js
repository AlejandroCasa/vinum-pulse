/** Hardened wine-label scanner & Human-in-the-Loop pre-fill UI module. */

import { escapeHtml, showToast, state, translateWineType } from "./api.js";

function revokePreviewUrl() {
    if (state.labelScanPreviewUrl) {
        URL.revokeObjectURL(state.labelScanPreviewUrl);
        state.labelScanPreviewUrl = null;
    }
}

export function syncAddWineCellarFieldsVisibility() {
    const chk = document.getElementById("new-wine-add-to-cellar");
    const fields = document.getElementById("new-wine-cellar-fields");
    const submitBtn = document.getElementById("btn-submit-add-wine");
    if (fields && chk) {
        fields.classList.toggle("hidden", !chk.checked);
    }
    if (submitBtn) {
        if (state.selectedMatchedWineId) {
            submitBtn.textContent = "Añadir Botella a Mi Bodega";
        } else if (chk && chk.checked) {
            submitBtn.textContent = "Guardar Vino y Añadir a Bodega";
        } else {
            submitBtn.textContent = "Analizar y Guardar Vino";
        }
    }
}

export function clearSelectedMatchedWine() {
    state.selectedMatchedWineId = "";
    state.selectedMatchedWineName = "";
    state.selectedMatchedWinePrice = 0;
    const banner = document.getElementById("selected-catalog-match-banner");
    const label = document.getElementById("selected-catalog-match-label");
    if (banner) banner.classList.add("hidden");
    if (label) label.textContent = "";
    syncAddWineCellarFieldsVisibility();
}

export function selectMatchedCatalogWine(match) {
    state.selectedMatchedWineId = match.wine_id;
    state.selectedMatchedWineName = match.name;
    state.selectedMatchedWinePrice = Number(match.price_eur || 0);
    const banner = document.getElementById("selected-catalog-match-banner");
    const label = document.getElementById("selected-catalog-match-label");
    const chk = document.getElementById("new-wine-add-to-cellar");
    if (chk) chk.checked = true;
    if (label) {
        label.textContent = `Vinculado al catálogo: ${match.name} (${match.vintage}) · ${match.appellation}`;
    }
    if (banner) banner.classList.remove("hidden");
    syncAddWineCellarFieldsVisibility();
}

export function resetLabelScannerState() {
    revokePreviewUrl();
    clearSelectedMatchedWine();
    const fileInput = document.getElementById("label-scan-input");
    const feedback = document.getElementById("label-scan-feedback");
    const preview = document.getElementById("label-scan-preview");
    const status = document.getElementById("label-scan-status");
    const badge = document.getElementById("label-scan-confidence-badge");
    const meta = document.getElementById("label-scan-meta");
    const matchesEl = document.getElementById("label-scan-matches");
    if (fileInput) fileInput.value = "";
    if (feedback) feedback.classList.add("hidden");
    if (preview) {
        preview.src = "";
        preview.classList.add("hidden");
    }
    if (status) status.textContent = "Listo para escanear";
    if (badge) {
        badge.textContent = "";
        badge.classList.add("hidden");
    }
    if (meta) meta.textContent = "";
    if (matchesEl) {
        matchesEl.innerHTML = "";
        matchesEl.classList.add("hidden");
    }
}

export function renderLabelConfidenceBadge(confidence, provider) {
    const badge = document.getElementById("label-scan-confidence-badge");
    if (!badge) return;
    const pct = Math.round(Math.max(0, Math.min(1, Number(confidence || 0))) * 100);
    let cls = "bg-amber-100 text-amber-900 border-amber-300";
    if (pct >= 80) cls = "bg-sage/15 text-sage border-sage/35";
    else if (pct >= 55) cls = "bg-brass/15 text-brass border-brass/35";
    badge.className = `text-[10px] font-mono px-2 py-0.5 rounded border ${cls}`;
    badge.textContent = `Confianza ${pct}% · ${provider || "local"}`;
    badge.classList.remove("hidden");
}

function prefillWineFormFromScan(scanData) {
    const setIfPresent = (id, value) => {
        const el = document.getElementById(id);
        if (el && value !== null && value !== undefined && String(value).trim() !== "") {
            el.value = String(value);
        }
    };
    setIfPresent("new-wine-name", scanData.name);
    setIfPresent("new-wine-vintage", scanData.vintage);
    setIfPresent("new-wine-winery", scanData.winery);
    setIfPresent("new-wine-appellation", scanData.appellation);
    setIfPresent("new-wine-country", scanData.country);
    setIfPresent("new-wine-type", scanData.wine_type);

    const notesEl = document.getElementById("new-wine-notes");
    if (notesEl && !notesEl.value.trim() && scanData.grape) {
        notesEl.value = `Varietal detectado en etiqueta: ${scanData.grape}.`;
    }

    const chk = document.getElementById("new-wine-add-to-cellar");
    if (chk) chk.checked = true;
    syncAddWineCellarFieldsVisibility();
    document.getElementById("new-wine-winery")?.dispatchEvent(new Event("input"));
}

function renderLabelCatalogMatches(matches) {
    const container = document.getElementById("label-scan-matches");
    if (!container) return;
    if (!Array.isArray(matches) || matches.length === 0) {
        container.innerHTML = `<p class="text-[11px] font-mono text-walnut">Sin coincidencias exactas en el catálogo: revisa los campos y confirma para crearlo.</p>`;
        container.classList.remove("hidden");
        return;
    }
    container.innerHTML = `
        <div class="text-[10px] font-mono uppercase tracking-wider text-bordeaux font-semibold">Coincidencias detectadas en el catálogo</div>
        ${matches.slice(0, 3).map((m, idx) => `
            <div class="flex flex-wrap items-center justify-between gap-2 px-2.5 py-2 rounded bg-cream border border-espresso/12 text-xs">
                <div class="min-w-0">
                    <div class="font-serif text-base text-espresso leading-tight truncate">${escapeHtml(m.name)} <span class="text-[11px] font-mono text-walnut">(${escapeHtml(m.vintage)})</span></div>
                    <div class="text-[10px] font-mono text-walnut truncate">${escapeHtml(m.winery)} · ${escapeHtml(m.appellation)} · ${escapeHtml(translateWineType(m.wine_type))} · ${Math.round(Number(m.match_score || 0) * 100)}%</div>
                </div>
                <button type="button" data-match-idx="${idx}" class="btn-select-scan-match shrink-0 px-2.5 py-1 rounded border border-bordeaux/35 text-bordeaux hover:bg-bordeaux hover:text-cream text-[10px] font-mono transition cursor-pointer">
                    Usar existente
                </button>
            </div>
        `).join("")}
    `;
    container.classList.remove("hidden");
    container.querySelectorAll(".btn-select-scan-match").forEach(btn => {
        btn.addEventListener("click", () => {
            const idx = parseInt(btn.getAttribute("data-match-idx") || "-1", 10);
            if (matches[idx]) {
                selectMatchedCatalogWine(matches[idx]);
                showToast(`Seleccionado ${matches[idx].name} para añadir directo a Bodega`);
            }
        });
    });
}

export async function uploadAndScanWineLabel(file) {
    if (!file) return;
    const feedback = document.getElementById("label-scan-feedback");
    const preview = document.getElementById("label-scan-preview");
    const status = document.getElementById("label-scan-status");
    const badge = document.getElementById("label-scan-confidence-badge");
    const meta = document.getElementById("label-scan-meta");
    const errEl = document.getElementById("add-wine-error");

    clearSelectedMatchedWine();
    revokePreviewUrl();
    if (errEl) errEl.classList.add("hidden");
    if (feedback) feedback.classList.remove("hidden");
    if (preview) {
        state.labelScanPreviewUrl = URL.createObjectURL(file);
        preview.src = state.labelScanPreviewUrl;
        preview.classList.remove("hidden");
    }
    if (status) status.textContent = "Sanitizando EXIF y analizando etiqueta...";
    if (badge) badge.classList.add("hidden");
    if (meta) meta.textContent = "";

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch("/api/v1/wines/scan-label", {
            method: "POST",
            body: formData
        });
        const body = await res.json().catch(() => ({}));
        if (!res.ok) {
            if (status) status.textContent = body.detail || "No se pudo analizar la etiqueta.";
            return;
        }
        if (status) status.textContent = "Etiqueta leída. Revisa antes de confirmar.";
        renderLabelConfidenceBadge(body.confidence, body.provider);
        if (meta) {
            const kb = Math.max(1, Math.round(Number(body.sanitized_size_bytes || 0) / 1024));
            meta.textContent = `${body.sanitized_mime_type} · ${kb} KiB · EXIF/GPS eliminado`;
        }
        prefillWineFormFromScan(body);
        renderLabelCatalogMatches(body.catalog_matches || []);
        showToast("Etiqueta analizada: campos pre-rellenados para revisión");
    } catch (err) {
        console.error("Error scanning wine label:", err);
        if (status) status.textContent = "Error de conexión con el escáner de etiquetas.";
    }
}

export function wireLabelScannerEvents() {
    const fileInput = document.getElementById("label-scan-input");
    document.getElementById("btn-scan-label-upload")?.addEventListener("click", () => {
        fileInput?.click();
    });
    fileInput?.addEventListener("change", async (e) => {
        const file = e.target.files?.[0];
        if (file) {
            await uploadAndScanWineLabel(file);
            e.target.value = "";
        }
    });
    document.getElementById("btn-clear-catalog-match")?.addEventListener("click", () => {
        clearSelectedMatchedWine();
    });
    document.getElementById("new-wine-add-to-cellar")?.addEventListener("change", () => {
        syncAddWineCellarFieldsVisibility();
    });
}
