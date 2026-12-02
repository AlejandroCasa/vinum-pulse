/** Mi Bodega Personal, Analytics, Tasting Notes (1-5 ★) & Portable Export/Import (Tab 4). */

import {
    escapeHtml,
    showError,
    showToast,
    state,
    translateWineType
} from "./api.js";

export function populateCellarWineSelect() {
    const sel = document.getElementById("cellar-wine-select");
    if (!sel || state.allWines.length === 0) return;
    const sorted = [...state.allWines].sort((a, b) => a.name.localeCompare(b.name));
    sel.innerHTML = sorted.map(w =>
        `<option value="${escapeHtml(w.id)}">${escapeHtml(w.name)} — ${escapeHtml(w.appellation)} (${w.price_eur.toFixed(2)} €)</option>`
    ).join("");
    const priceInput = document.getElementById("cellar-price-input");
    if (priceInput && sorted[0]) priceInput.value = sorted[0].price_eur.toFixed(2);
}

export function computeCellarVintageWindow(wine) {
    if (!wine) return { status: "ready", semaphore: "green", label: "Listo para disfrutar", badgeClass: "bg-sage/15 text-sage border-sage/30" };
    const currentYear = 2026;
    const peakEnd = (wine.vintage || 2020) + (wine.aging_potential_years || 6);
    const yearsRemaining = peakEnd - currentYear;
    if (yearsRemaining <= 2) {
        return { status: "priority", semaphore: "amber", label: `Consumo prioritario (≤${peakEnd})`, badgeClass: "bg-amber-100 text-amber-900 border-amber-300" };
    }
    if ((wine.aging_potential_years || 5) >= 15) {
        return { status: "aging", semaphore: "gold", label: `Potencial de guarda (${wine.vintage + 2}-${peakEnd})`, badgeClass: "bg-brass/15 text-brass border-brass/30" };
    }
    return { status: "ready", semaphore: "green", label: `En su cumbre hoy (${wine.vintage}-${peakEnd})`, badgeClass: "bg-sage/15 text-sage border-sage/30" };
}

export function setCellarWindowFilter(windowValue) {
    const aliasMap = { amber: "priority", gold: "aging", green: "ready" };
    state.cellarWindowFilter = aliasMap[windowValue] || windowValue || "all";
    document.querySelectorAll(".cellar-filter-btn").forEach(b => {
        const isMatch = b.getAttribute("data-window") === state.cellarWindowFilter;
        b.classList.toggle("is-active", isMatch);
        b.classList.toggle("bg-cream", !isMatch);
        b.classList.toggle("text-walnut", !isMatch);
    });
    document.querySelectorAll("#cellar-alert-quick-pills [data-alert-window]").forEach(b => {
        const mapped = aliasMap[b.getAttribute("data-alert-window")] || b.getAttribute("data-alert-window");
        b.classList.toggle("ring-2", mapped === state.cellarWindowFilter);
        b.classList.toggle("ring-bordeaux", mapped === state.cellarWindowFilter);
    });
    renderCellar();
}

export async function loadCellar() {
    try {
        const [resItems, resAnalytics] = await Promise.all([
            fetch("/api/v1/cellar"),
            fetch("/api/v1/cellar/analytics")
        ]);
        if (!resItems.ok) return;
        state.cellarItems = await resItems.json();
        state.cellarAnalytics = resAnalytics.ok ? await resAnalytics.json() : null;
        renderCellar();
    } catch (err) {
        console.warn("No se pudo cargar Mi Bodega:", err);
    }
}

function renderDiversificationGroup(title, buckets, translateLabel = false) {
    if (!buckets || buckets.length === 0) return "";
    const rows = buckets.slice(0, 4).map(b => {
        const label = translateLabel ? translateWineType(b.name) : b.name;
        return `
            <div class="space-y-1">
                <div class="flex justify-between items-baseline text-[11px] font-mono">
                    <span class="text-espresso truncate pr-2">${escapeHtml(label)}</span>
                    <span class="text-walnut tabular-nums shrink-0">${b.bottles} bot. (${b.share_pct.toFixed(0)}%)</span>
                </div>
                <div class="w-full h-1.5 rounded-full bg-butter overflow-hidden">
                    <div class="h-full bg-bordeaux rounded-full" style="width: ${Math.min(100, Math.max(4, b.share_pct))}%"></div>
                </div>
            </div>
        `;
    }).join("");
    return `<div class="space-y-2"><div class="text-[10px] font-mono uppercase tracking-wider text-bordeaux font-semibold">${escapeHtml(title)}</div>${rows}</div>`;
}

export function renderCellarAnalyticsInsights(analytics) {
    const divEl = document.getElementById("cellar-diversification-content");
    const alertsEl = document.getElementById("cellar-alerts-list");
    if (!analytics) return;

    if (divEl) {
        if (analytics.total_bottles === 0) {
            divEl.innerHTML = `<p class="text-xs text-walnut">Añade botellas para visualizar el reparto por país, apelación y tipología (incluyendo vermuts).</p>`;
        } else {
            divEl.innerHTML = `
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    ${renderDiversificationGroup("País", analytics.diversification_by_country)}
                    ${renderDiversificationGroup("Apelación", analytics.diversification_by_appellation)}
                    ${renderDiversificationGroup("Tipología", analytics.diversification_by_type, true)}
                </div>
            `;
        }
    }

    if (alertsEl) {
        const alerts = analytics.drinking_window_alerts || [];
        if (alerts.length === 0) {
            alertsEl.innerHTML = `<p class="text-xs text-walnut">Sin alertas activas de descorche.</p>`;
        } else {
            const badgeClasses = {
                amber: "bg-amber-100 text-amber-900 border-amber-300",
                gold: "bg-brass/15 text-brass border-brass/30",
                green: "bg-sage/15 text-sage border-sage/30"
            };
            alertsEl.innerHTML = alerts.map(a => `
                <div class="flex items-center justify-between gap-3 p-2.5 rounded border border-espresso/10 bg-butter/35">
                    <div class="min-w-0">
                        <div class="font-serif text-base text-espresso leading-tight truncate">${escapeHtml(a.wine_name)} <span class="text-xs font-mono text-walnut">(${escapeHtml(a.vintage)})</span></div>
                        <div class="text-[10px] font-mono text-walnut truncate">${escapeHtml(a.window_label)} · ${a.quantity} bot.</div>
                    </div>
                    <button type="button" data-alert-filter="${escapeHtml(a.semaphore)}" class="btn-alert-jump shrink-0 text-[10px] font-mono px-2 py-0.5 rounded border ${badgeClasses[a.semaphore] || badgeClasses.green} cursor-pointer">
                        ${a.years_remaining <= 0 ? "Abrir ya" : `${a.years_remaining}a`}
                    </button>
                </div>
            `).join("");
            alertsEl.querySelectorAll(".btn-alert-jump").forEach(btn => {
                btn.addEventListener("click", () => {
                    setCellarWindowFilter(btn.getAttribute("data-alert-filter") || "all");
                });
            });
        }
    }
}

export function updateCellarAnalyticsAndHeader() {
    let totalBottles = 0;
    let totalCost = 0;
    let totalMarketValue = 0;
    const regions = new Set();
    const styleCounts = {};
    let readyCount = 0;
    let priorityCount = 0;
    let agingCount = 0;

    state.cellarItems.forEach(item => {
        const qty = item.quantity || 0;
        const w = item.wine;
        const marketUnit = w ? w.price_eur : (item.purchase_price_eur || 0);
        const acqUnit = (item.purchase_price_eur && item.purchase_price_eur > 0) ? item.purchase_price_eur : marketUnit;
        totalBottles += qty;
        totalCost += qty * acqUnit;
        totalMarketValue += qty * marketUnit;
        if (w) {
            regions.add(w.appellation);
            const tLabel = translateWineType(w.wine_type);
            styleCounts[tLabel] = (styleCounts[tLabel] || 0) + qty;
        }
        const win = computeCellarVintageWindow(w);
        if (win.status === "priority") priorityCount += qty;
        else if (win.status === "aging") agingCount += qty;
        else readyCount += qty;
    });

    if (state.cellarAnalytics) {
        totalBottles = state.cellarAnalytics.total_bottles;
        totalCost = state.cellarAnalytics.total_acquisition_cost_eur;
        totalMarketValue = state.cellarAnalytics.total_market_value_eur;
    }
    const gainEur = state.cellarAnalytics ? state.cellarAnalytics.unrealized_gain_eur : (totalMarketValue - totalCost);
    const gainPct = state.cellarAnalytics ? state.cellarAnalytics.unrealized_gain_pct : (totalCost > 0 ? (gainEur / totalCost) * 100 : 0);

    document.getElementById("kpi-cellar-bottles").textContent = String(totalBottles);
    document.getElementById("kpi-cellar-value").textContent = `${totalMarketValue.toFixed(0)} €`;
    document.getElementById("tab-badge-bodega").textContent = String(totalBottles);

    document.getElementById("cellar-kpi-bottles").textContent = String(totalBottles);
    document.getElementById("cellar-kpi-refs").textContent = `${state.cellarItems.length} etiquetas distintas`;
    document.getElementById("cellar-kpi-valuation").textContent = `${totalMarketValue.toFixed(2)} €`;
    const avgPrice = totalBottles > 0 ? totalMarketValue / totalBottles : 0;
    document.getElementById("cellar-kpi-avg-price").textContent = `Coste: ${totalCost.toFixed(2)} € · Media: ${avgPrice.toFixed(2)} €`;
    const gainEl = document.getElementById("cellar-kpi-gain");
    if (gainEl) {
        const sign = gainEur >= 0 ? "+" : "";
        gainEl.textContent = `${sign}${gainEur.toFixed(2)} € (${sign}${gainPct.toFixed(1)}%)`;
        gainEl.className = `text-[11px] font-mono tabular-nums ${gainEur >= 0 ? "text-sage" : "text-bordeaux"}`;
    }
    document.getElementById("cellar-kpi-regions").textContent = String(
        state.cellarAnalytics ? (state.cellarAnalytics.diversification_by_appellation || []).length : regions.size
    );
    const breakdownText = Object.entries(styleCounts).map(([k, v]) => `${k}: ${v}`).join(" · ");
    document.getElementById("cellar-style-breakdown").textContent = breakdownText || "Sin estilos registrados";
    document.getElementById("cellar-kpi-peak").textContent = `${readyCount} listas`;
    document.getElementById("cellar-kpi-peak-detail").textContent = `${priorityCount} prioritarias · ${agingCount} en guarda`;
    renderCellarAnalyticsInsights(state.cellarAnalytics);
}

function renderStarsMarkup(itemId, currentRating) {
    const ratingVal = Number(currentRating || 0);
    return [1, 2, 3, 4, 5].map(star => {
        const filled = star <= ratingVal;
        return `<button type="button" data-rate-item="${escapeHtml(itemId)}" data-rating="${star}" aria-label="Valorar ${star} de 5 estrellas" class="btn-cellar-star text-sm leading-none transition cursor-pointer ${filled ? "text-brass" : "text-espresso/25 hover:text-brass/70"}">${filled ? "★" : "☆"}</button>`;
    }).join("");
}

export function renderCellar() {
    updateCellarAnalyticsAndHeader();
    const listEl = document.getElementById("cellar-inventory-list");
    if (!listEl) return;

    const filtered = state.cellarItems.filter(item => {
        const w = item.wine || {};
        const win = computeCellarVintageWindow(item.wine);
        if (state.cellarWindowFilter !== "all" && win.status !== state.cellarWindowFilter) return false;
        if (state.cellarSearchQuery) {
            const hay = `${w.name || item.wine_id} ${w.winery || ""} ${w.appellation || ""} ${item.storage_location || ""} ${item.notes || ""} ${item.tasting_notes || ""}`.toLowerCase();
            if (!hay.includes(state.cellarSearchQuery)) return false;
        }
        return true;
    });

    if (state.cellarItems.length === 0) {
        listEl.innerHTML = `
            <div class="bg-butter/40 border border-espresso/15 rounded p-8 text-center space-y-3">
                <p class="font-serif text-2xl text-espresso">Tu bodega personal está vacía</p>
                <p class="text-xs text-walnut max-w-md mx-auto">
                    Añade tu primera botella desde el formulario lateral o explora el Atlas y La Carte usando los botones "+ Añadir a Bodega".
                </p>
                <div class="flex justify-center gap-3 pt-1">
                    <button type="button" onclick="switchTab('carte')" class="px-4 py-2 bg-bordeaux text-cream text-xs font-mono rounded cursor-pointer">Explorar La Carte →</button>
                    <button type="button" onclick="switchTab('atlas')" class="px-4 py-2 bg-cream border border-espresso/20 text-espresso text-xs font-mono rounded cursor-pointer">Ir al Atlas →</button>
                </div>
            </div>
        `;
        return;
    }

    if (filtered.length === 0) {
        listEl.innerHTML = `<div class="bg-butter/40 border border-espresso/12 rounded p-6 text-center text-xs text-walnut">No hay botellas en tu bodega que coincidan con el filtro seleccionado.</div>`;
        return;
    }

    listEl.innerHTML = filtered.map(item => {
        const w = item.wine || { id: item.wine_id, name: item.wine_id, winery: "", appellation: "", vintage: "", price_eur: item.purchase_price_eur || 0 };
        const win = computeCellarVintageWindow(item.wine);
        const unitPrice = item.purchase_price_eur > 0 ? item.purchase_price_eur : (w.price_eur || 0);
        const subtotal = unitPrice * item.quantity;

        return `
            <article class="bg-cream border border-espresso/15 rounded p-5 flex flex-col sm:flex-row justify-between gap-4 shadow-2xs">
                <div class="space-y-2.5 flex-1">
                    <div class="flex flex-wrap items-center gap-2 text-[10px] font-mono">
                        <span class="text-bordeaux uppercase font-semibold">${escapeHtml(w.appellation)}</span>
                        <span class="px-2 py-0.5 rounded border ${win.badgeClass}">${escapeHtml(win.label)}</span>
                        <span class="px-2 py-0.5 rounded bg-butter border border-espresso/10 text-walnut">${escapeHtml(item.storage_location || "Bodega Principal")}</span>
                    </div>
                    <div>
                        <h4 class="font-serif text-2xl text-espresso leading-tight">${escapeHtml(w.name)} <span class="text-base font-mono text-walnut">(${escapeHtml(w.vintage || "")})</span></h4>
                        <p class="text-xs font-mono text-walnut">${escapeHtml(w.winery)}</p>
                    </div>
                    ${item.notes ? `<p class="text-xs italic text-walnut bg-butter/45 px-2.5 py-1.5 rounded border-l-2 border-brass">${escapeHtml(item.notes)}</p>` : ""}

                    <div class="bg-butter/35 border border-espresso/10 rounded p-2.5 space-y-2">
                        <div class="flex flex-wrap items-center justify-between gap-2">
                            <span class="text-[10px] font-mono uppercase tracking-wider text-walnut">Mi Cata Personal</span>
                            <div class="flex items-center gap-1" role="group" aria-label="Valoración en estrellas">
                                ${renderStarsMarkup(item.id, item.personal_rating)}
                                <span class="ml-1 text-[10px] font-mono text-walnut tabular-nums">${item.personal_rating ? `${item.personal_rating}/5` : "Sin puntuar"}</span>
                            </div>
                        </div>
                        <div class="flex items-center gap-2">
                            <input type="text" data-tasting-input="${escapeHtml(item.id)}" value="${escapeHtml(item.tasting_notes || "")}" placeholder="Anota tus impresiones de cata (ej. fruta negra, acidez vibrante)..." class="flex-1 bg-cream border border-espresso/15 rounded px-2.5 py-1 text-xs text-espresso placeholder:text-walnut/50 focus:border-bordeaux focus:ring-0" />
                            <button type="button" data-save-tasting="${escapeHtml(item.id)}" class="btn-save-tasting px-2.5 py-1 rounded bg-butter hover:bg-bordeaux hover:text-cream border border-espresso/15 text-[10px] font-mono text-espresso transition cursor-pointer shrink-0">Guardar cata</button>
                        </div>
                    </div>

                    <div class="flex flex-wrap items-center gap-3 pt-1 text-[11px] font-mono">
                        <button type="button" data-bridge-atlas="${escapeHtml(item.wine_id)}" class="btn-cellar-atlas text-bordeaux hover:underline cursor-pointer">Ver en Atlas →</button>
                        <span class="text-espresso/25">|</span>
                        <button type="button" data-bridge-carte="${escapeHtml(w.appellation)}" data-wine-id="${escapeHtml(item.wine_id)}" class="btn-cellar-carte text-walnut hover:text-espresso hover:underline cursor-pointer">Explorar en La Carte →</button>
                    </div>
                </div>

                <div class="flex sm:flex-col items-center sm:items-end justify-between gap-3 shrink-0 border-t sm:border-t-0 pt-3 sm:pt-0 border-espresso/10">
                    <div class="text-left sm:text-right">
                        <div class="font-mono text-lg font-semibold text-espresso tabular-nums">${subtotal.toFixed(2)} €</div>
                        <div class="text-[11px] font-mono text-walnut tabular-nums">${unitPrice.toFixed(2)} € / bot.</div>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <button type="button" data-item-id="${escapeHtml(item.id)}" class="btn-cellar-dec w-7 h-7 rounded border border-espresso/20 bg-butter hover:bg-bordeaux hover:text-cream font-mono text-sm transition cursor-pointer" title="Descorchar 1 botella">-1</button>
                        <span class="px-2.5 font-mono text-sm font-semibold tabular-nums">${item.quantity}</span>
                        <button type="button" data-wine-id="${escapeHtml(item.wine_id)}" data-price="${unitPrice}" data-loc="${escapeHtml(item.storage_location || "Bodega Principal")}" class="btn-cellar-inc w-7 h-7 rounded border border-espresso/20 bg-butter hover:bg-bordeaux hover:text-cream font-mono text-sm transition cursor-pointer" title="Añadir 1 botella">+1</button>
                        <button type="button" data-item-id="${escapeHtml(item.id)}" data-qty="${item.quantity}" class="btn-cellar-del ml-1 px-2 h-7 rounded border border-bordeaux/30 text-bordeaux hover:bg-bordeaux hover:text-cream font-mono text-[10px] transition cursor-pointer" title="Eliminar registro">Vaciar</button>
                    </div>
                </div>
            </article>
        `;
    }).join("");

    listEl.querySelectorAll(".btn-cellar-star").forEach(btn => {
        btn.addEventListener("click", async () => {
            const itemId = btn.getAttribute("data-rate-item");
            const rating = parseInt(btn.getAttribute("data-rating") || "0", 10);
            if (itemId && rating >= 1 && rating <= 5) {
                await updateCellarTastingNote(itemId, { personal_rating: rating });
            }
        });
    });

    listEl.querySelectorAll(".btn-save-tasting").forEach(btn => {
        btn.addEventListener("click", async () => {
            const itemId = btn.getAttribute("data-save-tasting");
            const input = listEl.querySelector(`input[data-tasting-input="${CSS.escape(itemId)}"]`);
            if (itemId && input) {
                await updateCellarTastingNote(itemId, { tasting_notes: input.value.trim() });
            }
        });
    });

    listEl.querySelectorAll(".btn-cellar-dec").forEach(btn => {
        btn.addEventListener("click", () => decrementCellarItem(btn.getAttribute("data-item-id"), 1));
    });
    listEl.querySelectorAll(".btn-cellar-del").forEach(btn => {
        btn.addEventListener("click", () => decrementCellarItem(btn.getAttribute("data-item-id"), parseInt(btn.getAttribute("data-qty") || "1", 10)));
    });
    listEl.querySelectorAll(".btn-cellar-inc").forEach(btn => {
        btn.addEventListener("click", async () => {
            const wid = btn.getAttribute("data-wine-id");
            const price = parseFloat(btn.getAttribute("data-price") || "0");
            const loc = btn.getAttribute("data-loc") || "Bodega Principal";
            await postCellarAddition(wid, 1, price, loc, "", true);
        });
    });
    listEl.querySelectorAll(".btn-cellar-atlas").forEach(btn => {
        btn.addEventListener("click", () => state.actions.bridgeWineToAtlas(btn.getAttribute("data-bridge-atlas")));
    });
    listEl.querySelectorAll(".btn-cellar-carte").forEach(btn => {
        btn.addEventListener("click", () => {
            const app = btn.getAttribute("data-bridge-carte") || "";
            const wid = btn.getAttribute("data-wine-id") || "";
            state.catalogSearchQuery = "";
            state.catalogCountryFilter = "";
            state.catalogTypeFilter = "";
            state.catalogPriceFilter = "";
            state.catalogDoFilter = app;
            state.catalogCurrentPage = 1;
            state.highlightedCatalogWineId = wid;
            const searchEl = document.getElementById("catalog-search-input");
            const countryEl = document.getElementById("catalog-country-filter");
            const priceEl = document.getElementById("catalog-price-filter");
            const doEl = document.getElementById("catalog-do-filter");
            if (searchEl) searchEl.value = "";
            if (countryEl) countryEl.value = "";
            if (priceEl) priceEl.value = "";
            state.actions.populateCatalogFilters();
            if (doEl) doEl.value = app;
            state.actions.renderWineCatalog();
            state.actions.switchTab("carte", true);
            setTimeout(() => document.getElementById("catalog-section")?.scrollIntoView({ behavior: "smooth" }), 100);
        });
    });
}

export async function postCellarAddition(
    wineId,
    quantity,
    priceEur,
    location,
    notes,
    showFeedback = true,
    personalRating = null,
    tastingNotes = ""
) {
    try {
        const bodyPayload = {
            wine_id: wineId,
            quantity: quantity,
            purchase_price_eur: priceEur,
            storage_location: location || "Bodega Principal",
            notes: notes || "",
            tasting_notes: tastingNotes || ""
        };
        if (personalRating !== null && personalRating >= 1 && personalRating <= 5) {
            bodyPayload.personal_rating = personalRating;
        }
        const res = await fetch("/api/v1/cellar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(bodyPayload)
        });
        if (!res.ok) {
            showError("No se pudo guardar la botella en Mi Bodega.");
            return false;
        }
        const saved = await res.json();
        await loadCellar();
        if (showFeedback) {
            const name = (saved.wine && saved.wine.name) ? saved.wine.name : wineId;
            showToast(`${name} (+${quantity}) guardado en Mi Bodega`, {
                actionLabel: state.activeTab !== "bodega" ? "Ver Bodega →" : null,
                onAction: () => state.actions.switchTab("bodega")
            });
        }
        return true;
    } catch (err) {
        console.error("Error adding to cellar:", err);
        showError("Error de red al guardar en Mi Bodega.");
        return false;
    }
}

export async function quickAddWineToCellar(wineId, sourceLabel) {
    const wine = state.allWines.find(w => w.id === wineId);
    const price = wine ? wine.price_eur : 0;
    const note = sourceLabel ? `Añadido desde ${sourceLabel}` : "";
    await postCellarAddition(wineId, 1, price, "Bodega Principal", note, true);
}

export async function handleCellarFormSubmit() {
    const wineId = document.getElementById("cellar-wine-select")?.value;
    const qty = parseInt(document.getElementById("cellar-qty-input")?.value || "1", 10);
    const price = parseFloat(document.getElementById("cellar-price-input")?.value || "0");
    const location = document.getElementById("cellar-location-input")?.value || "Bodega Principal";
    const notes = document.getElementById("cellar-notes-input")?.value || "";
    const rawRating = document.getElementById("cellar-rating-input")?.value;
    const personalRating = rawRating ? parseInt(rawRating, 10) : null;
    const tastingNotes = document.getElementById("cellar-tasting-notes-input")?.value || "";
    if (!wineId) return;
    const ok = await postCellarAddition(
        wineId,
        Math.max(1, qty),
        Math.max(0, price),
        location,
        notes,
        true,
        personalRating,
        tastingNotes
    );
    if (ok) {
        const notesEl = document.getElementById("cellar-notes-input");
        const tastingEl = document.getElementById("cellar-tasting-notes-input");
        const ratingEl = document.getElementById("cellar-rating-input");
        if (notesEl) notesEl.value = "";
        if (tastingEl) tastingEl.value = "";
        if (ratingEl) ratingEl.value = "";
    }
}

export async function updateCellarTastingNote(itemId, updates) {
    try {
        const res = await fetch(`/api/v1/cellar/${encodeURIComponent(itemId)}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(updates)
        });
        if (!res.ok) {
            showError("No se pudo actualizar la nota de cata.");
            return;
        }
        await loadCellar();
        showToast("Nota de cata y valoración guardadas");
    } catch (err) {
        console.error("Error updating tasting notes:", err);
        showError("Error de red al guardar la valoración.");
    }
}

export async function decrementCellarItem(itemId, quantity) {
    try {
        const res = await fetch(`/api/v1/cellar/${encodeURIComponent(itemId)}?quantity=${quantity}`, {
            method: "DELETE"
        });
        if (!res.ok) return;
        await loadCellar();
        showToast(quantity > 1 ? "Registro retirado de Mi Bodega" : "1 botella descorchada de Mi Bodega", { variant: "warning" });
    } catch (err) {
        console.error("Error updating cellar:", err);
    }
}

export async function exportCellarBackup(format) {
    const fmt = format === "csv" ? "csv" : "json";
    try {
        const res = await fetch(`/api/v1/cellar/export?format=${fmt}`);
        if (!res.ok) {
            showError("No se pudo exportar la copia de seguridad de Mi Bodega.");
            return;
        }
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `vinum-pulse-bodega.${fmt}`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        showToast(`Copia de seguridad ${fmt.toUpperCase()} descargada`);
    } catch (err) {
        console.error("Error exporting cellar backup:", err);
        showError("Error de red al exportar Mi Bodega.");
    }
}

export async function importCellarBackup(file) {
    if (!file) return;
    try {
        const text = await file.text();
        const isCsv = file.name.toLowerCase().endsWith(".csv");
        const payload = isCsv ? { raw_csv: text } : JSON.parse(text);
        const res = await fetch("/api/v1/cellar/import", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const errBody = await res.json().catch(() => ({}));
            showError(errBody.detail || "Formato de backup no válido.");
            return;
        }
        const summary = await res.json();
        await loadCellar();
        showToast(`Importadas ${summary.imported} referencias (${summary.skipped} omitidas)`);
    } catch (err) {
        console.error("Error importing cellar backup:", err);
        showError("No se pudo leer o importar el archivo de backup.");
    }
}
