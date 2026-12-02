/** La Carte, Sommelier Pairing Workbench & Scalable European Wine Catalog (Tab 2). */

import {
    CANONICAL_CATEGORIES,
    escapeHtml,
    getCategoryForDish,
    hideError,
    showError,
    state,
    translateWineType
} from "./api.js";
import { renderRadarChart } from "./charts.js";

export function renderActiveDishChip() {
    const cur = state.allDishes.find(d => d.id === state.selectedDishId);
    if (!cur) return;
    const cat = getCategoryForDish(cur);
    document.getElementById("active-dish-category").textContent = cat;
    document.getElementById("active-dish-name").textContent = cur.name;
    document.getElementById("active-dish-desc").textContent = cur.description || "";
}

export function renderDishes() {
    const grid = document.getElementById("dish-grid");
    document.getElementById("dish-counter").textContent = `${state.allDishes.length} platos`;

    const grouped = {};
    CANONICAL_CATEGORIES.forEach(cat => { grouped[cat] = []; });
    state.allDishes.forEach(dish => {
        const cat = getCategoryForDish(dish);
        if (!grouped[cat]) grouped[cat] = [];
        grouped[cat].push(dish);
    });

    grid.innerHTML = CANONICAL_CATEGORIES.filter(cat => grouped[cat] && grouped[cat].length > 0).map(catName => {
        const dishes = grouped[catName];
        const isExpanded = state.expandedCategory === catName;
        return `
            <div class="carte-section rounded border border-espresso/12 overflow-hidden bg-cream/60 transition">
                <button type="button" class="carte-section-header w-full flex items-center justify-between py-2.5 px-3 bg-butter/40 hover:bg-butter/80 transition text-left cursor-pointer" data-category="${escapeHtml(catName)}">
                    <div class="flex items-center gap-2">
                        <span class="font-serif text-base text-espresso">${escapeHtml(catName)}</span>
                        <span class="text-[10px] font-mono text-walnut tabular-nums">(${dishes.length})</span>
                    </div>
                    <span class="text-xs font-mono text-bordeaux transform transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}">▾</span>
                </button>
                <div class="carte-section-body ${isExpanded ? "block" : "hidden"} divide-y divide-espresso/10 border-t border-espresso/10 bg-cream">
                    ${dishes.map(dish => {
                        const isActive = dish.id === state.selectedDishId;
                        return `
                            <button type="button" data-dish-id="${escapeHtml(dish.id)}" class="dish-row w-full text-left py-2.5 px-3 rounded-none cursor-pointer ${isActive ? "is-active bg-butter/80" : "hover:bg-butter/40"}">
                                <div class="flex items-baseline justify-between gap-2">
                                    <span class="font-serif text-lg ${isActive ? "text-bordeaux font-medium" : "text-espresso"}">${escapeHtml(dish.name)}</span>
                                    <span class="text-[10px] font-mono text-walnut shrink-0">${escapeHtml(dish.suggested_wine_type || "")}</span>
                                </div>
                                <p class="text-xs text-walnut line-clamp-1 mt-0.5">${escapeHtml(dish.description)}</p>
                            </button>
                        `;
                    }).join("")}
                </div>
            </div>
        `;
    }).join("");

    grid.querySelectorAll(".carte-section-header").forEach(header => {
        header.addEventListener("click", () => {
            const cat = header.getAttribute("data-category");
            state.expandedCategory = (state.expandedCategory === cat) ? null : cat;
            renderDishes();
        });
    });

    grid.querySelectorAll(".dish-row").forEach(el => {
        el.addEventListener("click", () => {
            state.selectedDishId = el.getAttribute("data-dish-id");
            state.expandedCategory = null;
            renderActiveDishChip();
            renderDishes();
            fetchRecommendation();
            const atlasDishSel = document.getElementById("atlas-radar-dish-select");
            if (atlasDishSel) {
                atlasDishSel.value = state.selectedDishId;
                if (state.activeAtlasFeature) state.actions.updateAtlasRadar?.(state.activeAtlasFeature);
            }
        });
    });
}

export function toggleTastingNotes() {
    const panel = document.getElementById("res-notes-panel");
    const btn = document.getElementById("btn-toggle-tasting-notes");
    const label = document.getElementById("btn-toggle-tasting-notes-label");
    const icon = document.getElementById("btn-toggle-tasting-notes-icon");
    if (!panel || !btn) return;

    const isExpanded = btn.getAttribute("aria-expanded") === "true";
    if (isExpanded) {
        panel.classList.add("hidden");
        btn.setAttribute("aria-expanded", "false");
        label.textContent = "Ver notas de cata completas del sumiller";
        icon.textContent = "▾";
    } else {
        panel.classList.remove("hidden");
        btn.setAttribute("aria-expanded", "true");
        label.textContent = "Ocultar notas de cata del sumiller";
        icon.textContent = "▴";
    }
}

export async function fetchRecommendation() {
    hideError();
    const budget = parseFloat(document.getElementById("budget-slider").value);
    const payload = {
        dish_id: state.selectedDishId,
        max_budget_eur: budget,
        preferred_type: state.preferredType,
        preferred_country: state.preferredCountry
    };

    try {
        const res = await fetch("/api/v1/pairings/recommend", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const err = await res.json();
            showError(err.detail || "No hay vinos disponibles para esta selección.");
            return;
        }
        const data = await res.json();
        state.currentPairingRec = data;
        updateUI(data);
    } catch (err) {
        showError("Error de conexión con el motor de maridaje.");
        console.error("Error fetching recommendation:", err);
    }
}

export function getBottleSilhouette(wine) {
    if (wine.bottle_silhouette) return wine.bottle_silhouette;
    const type = (wine.wine_type || "").toLowerCase();
    const glass = (wine.glass_type || "").toLowerCase();
    const app = (wine.appellation || "").toLowerCase();

    if (type === "sparkling" || app.includes("cava") || app.includes("corpinnat")) {
        return "Espumosa";
    }
    if (type === "fortified" || app.includes("jerez") || glass.includes("jerez")) {
        return "Jerezana";
    }
    if (glass.includes("borgoña") || app.includes("bierzo") || app.includes("priorat") || app.includes("ribeira")) {
        return "Borgoña";
    }
    return "Bordelesa";
}

export function renderBottleVisual(wine) {
    const container = document.getElementById("res-bottle-svg-container");
    const img = document.getElementById("res-bottle-img");
    const badge = document.getElementById("res-bottle-badge");
    if (!container || !wine) return;

    if (wine.image_url) {
        img.src = wine.image_url;
        img.alt = wine.name;
        img.classList.remove("hidden");
        container.classList.add("hidden");
        img.onerror = () => {
            img.classList.add("hidden");
            container.classList.remove("hidden");
        };
    } else {
        img.classList.add("hidden");
        container.classList.remove("hidden");
    }

    const silhouette = getBottleSilhouette(wine);
    badge.textContent = `Botella ${silhouette}`;

    let glassColor = "#3B0F17";
    let capsuleColor = "#9C6F38";
    let bodyPath = "";
    let capsulePath = "";
    let labelY = 115;
    let labelHeight = 72;
    let labelWidth = 44;
    let labelX = 28;

    if (silhouette === "Bordelesa") {
        glassColor = "#3B0F17";
        capsuleColor = "#9C6F38";
        bodyPath = "M 26 245 C 26 248 74 248 74 245 L 74 105 C 73 90 57 82 57 38 L 59 38 L 59 30 L 41 30 L 41 38 L 43 38 C 43 82 27 90 26 105 Z";
        capsulePath = "M 41 30 L 59 30 L 59 62 L 41 62 Z";
    } else if (silhouette === "Borgoña") {
        glassColor = "#521822";
        capsuleColor = "#D4AF37";
        bodyPath = "M 20 245 C 20 249 80 249 80 245 L 79 160 C 76 115 57 80 57 38 L 59 38 L 59 30 L 41 30 L 41 38 L 43 38 C 43 80 24 115 21 160 Z";
        capsulePath = "M 41 30 L 59 30 L 59 62 L 41 62 Z";
        labelY = 135;
        labelHeight = 65;
        labelWidth = 48;
        labelX = 26;
    } else if (silhouette === "Jerezana") {
        glassColor = "#2A1E17";
        capsuleColor = "#8A2B1D";
        bodyPath = "M 26 245 C 26 248 74 248 74 245 L 74 105 C 73 92 57 82 57 66 C 60 58 57 50 57 38 L 59 38 L 59 30 L 41 30 L 41 38 L 43 38 C 43 50 40 58 43 66 C 43 82 27 92 26 105 Z";
        capsulePath = "M 41 30 L 59 30 L 59 58 L 41 58 Z";
    } else if (silhouette === "Espumosa") {
        glassColor = "#354230";
        capsuleColor = "#D4AF37";
        bodyPath = "M 21 245 C 21 249 79 249 79 245 L 78 155 C 75 110 58 78 58 38 L 60 38 L 60 28 L 40 28 L 40 38 L 42 38 C 42 78 25 110 22 155 Z";
        capsulePath = "M 40 28 L 60 28 L 60 68 C 55 70 45 70 40 68 Z";
        labelY = 130;
        labelHeight = 65;
        labelWidth = 46;
        labelX = 27;
    }

    const rawApp = (wine.appellation || "Vino de España").replace("D.O.Ca. ", "").replace("D.O.Q. ", "").replace("D.O. ", "").toUpperCase();
    const appText = escapeHtml(rawApp.length > 14 ? rawApp.substring(0, 12) + "…" : rawApp);

    const wineWords = (wine.name || "").split(" ");
    let line1 = wine.name || "";
    let line2 = "";
    if (wineWords.length > 2) {
        line1 = wineWords.slice(0, 2).join(" ");
        line2 = wineWords.slice(2, 5).join(" ");
    }
    if (line1.length > 13) line1 = line1.substring(0, 11) + "…";
    if (line2.length > 13) line2 = line2.substring(0, 11) + "…";

    const wineryRaw = wine.winery || "";
    const wineryText = escapeHtml(wineryRaw.length > 14 ? wineryRaw.substring(0, 12) + "…" : wineryRaw);

    container.innerHTML = `
        <svg viewBox="0 0 100 260" class="w-24 sm:w-28 h-auto select-none drop-shadow-sm" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="glassGrad-${silhouette}" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="${glassColor}" stop-opacity="0.95" />
                    <stop offset="25%" stop-color="${glassColor}" stop-opacity="0.75" />
                    <stop offset="65%" stop-color="${glassColor}" stop-opacity="0.9" />
                    <stop offset="100%" stop-color="${glassColor}" stop-opacity="1" />
                </linearGradient>
                <linearGradient id="capsuleGrad-${silhouette}" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="${capsuleColor}" />
                    <stop offset="50%" stop-color="#FAF6EE" stop-opacity="0.6" />
                    <stop offset="100%" stop-color="${capsuleColor}" />
                </linearGradient>
            </defs>

            <ellipse cx="50" cy="249" rx="28" ry="5" fill="rgba(35, 27, 22, 0.18)" />
            <path d="${bodyPath}" fill="url(#glassGrad-${silhouette})" stroke="rgba(35, 27, 22, 0.4)" stroke-width="1.2" />
            <path d="M 30 110 L 30 235" stroke="rgba(255, 255, 255, 0.22)" stroke-width="2.5" stroke-linecap="round" />
            <path d="${capsulePath}" fill="url(#capsuleGrad-${silhouette})" stroke="rgba(35, 27, 22, 0.3)" stroke-width="0.8" />
            <line x1="40" y1="38" x2="60" y2="38" stroke="rgba(35, 27, 22, 0.3)" stroke-width="0.8" />

            <g transform="translate(${labelX}, ${labelY})">
                <rect x="0" y="0" width="${labelWidth}" height="${labelHeight}" rx="2" fill="#FAF6EE" stroke="#9C6F38" stroke-width="0.7" />
                <rect x="2" y="2" width="${labelWidth - 4}" height="${labelHeight - 4}" rx="1" fill="none" stroke="rgba(35, 27, 22, 0.12)" stroke-width="0.4" />

                <text x="${labelWidth / 2}" y="9" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="3.2" fill="#6B1D28" font-weight="600" letter-spacing="0.4">${appText}</text>
                <line x1="${labelWidth / 2 - 8}" y1="12" x2="${labelWidth / 2 + 8}" y2="12" stroke="#9C6F38" stroke-width="0.4" />

                <text x="${labelWidth / 2}" y="20" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="5.2" fill="#231B16" font-weight="bold">${escapeHtml(line1)}</text>
                ${line2 ? `<text x="${labelWidth / 2}" y="26" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="4.6" fill="#231B16">${escapeHtml(line2)}</text>` : ""}

                <text x="${labelWidth / 2}" y="${line2 ? 34 : 30}" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="3.8" font-style="italic" fill="#6A5A4F">${wineryText}</text>

                <text x="${labelWidth / 2}" y="${labelHeight - 12}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="3.6" fill="#231B16" font-weight="500">AÑADA ${escapeHtml(wine.vintage)}</text>
                <text x="${labelWidth / 2}" y="${labelHeight - 4}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="2.6" fill="#9C6F38" letter-spacing="0.2">${escapeHtml(silhouette.toUpperCase())}</text>
            </g>
        </svg>
    `;
}

export function updateUI(rec) {
    const wine = rec.primary_wine;
    document.getElementById("res-name").textContent = wine.name;
    document.getElementById("res-winery").textContent = wine.winery;
    document.getElementById("res-appellation").textContent = wine.appellation;
    document.getElementById("res-vintage").textContent = `Añada ${wine.vintage}`;
    document.getElementById("res-price").textContent = `${wine.price_eur.toFixed(2)} €`;
    document.getElementById("res-score").textContent = `${rec.compatibility_score.toFixed(1)}%`;
    document.getElementById("res-temp").textContent = `${wine.serving_temp_c.toFixed(0)} °C`;
    document.getElementById("res-decant").textContent = wine.decant_minutes > 0 ? `${wine.decant_minutes} min` : "Directo";
    document.getElementById("res-glass").textContent = wine.glass_type;
    document.getElementById("res-tagline").textContent = wine.tagline || (wine.winery + " · " + wine.appellation);
    document.getElementById("res-explanation").textContent = rec.sommelier_explanation;
    document.getElementById("res-notes").textContent = `«${wine.tasting_notes}»`;

    const fallbackEl = document.getElementById("res-fallback-note");
    if (fallbackEl) {
        if (rec.fallback_note) {
            fallbackEl.textContent = rec.fallback_note;
            fallbackEl.classList.remove("hidden");
        } else {
            fallbackEl.classList.add("hidden");
        }
    }

    const recipeWrap = document.getElementById("res-recipe-link-wrap");
    const recipeLink = document.getElementById("res-recipe-link");
    if (recipeWrap && recipeLink) {
        if (rec.dish_recipe_url) {
            recipeLink.href = rec.dish_recipe_url;
            recipeWrap.classList.remove("hidden");
        } else {
            recipeWrap.classList.add("hidden");
        }
    }

    renderBottleVisual(wine);

    const altGrid = document.getElementById("res-alternatives");
    if (rec.alternative_wines && rec.alternative_wines.length > 0) {
        altGrid.innerHTML = rec.alternative_wines.map(alt => `
            <div class="py-2.5 flex flex-wrap justify-between items-center gap-3 text-sm">
                <div>
                    <span class="font-serif text-lg text-espresso">${escapeHtml(alt.name)}</span>
                    <span class="text-xs text-walnut ml-2">${escapeHtml(alt.appellation)}</span>
                </div>
                <div class="flex items-center gap-3 shrink-0">
                    <span class="font-mono text-xs text-espresso tabular-nums">${alt.price_eur.toFixed(2)} €</span>
                    <button type="button" data-alt-wine-id="${escapeHtml(alt.id)}" class="btn-alt-add-cellar px-2 py-1 text-[10px] font-mono rounded border border-bordeaux/30 text-bordeaux hover:bg-bordeaux hover:text-cream transition cursor-pointer">
                        + Bodega
                    </button>
                </div>
            </div>
        `).join("");
        altGrid.querySelectorAll(".btn-alt-add-cellar").forEach(btn => {
            btn.addEventListener("click", () => {
                const wid = btn.getAttribute("data-alt-wine-id");
                if (wid) state.actions.quickAddWineToCellar(wid, "La Carte");
            });
        });
    } else {
        altGrid.innerHTML = `<p class="py-2 text-xs text-walnut italic">Sin alternativas adicionales bajo este presupuesto.</p>`;
    }

    renderRadarChart(rec.target_sensory, wine.sensory);
}

/* --- Scalable Searchable, Filterable, Groupable & Paginated Wine Catalog --- */

export function populateCatalogFilters() {
    const countrySelect = document.getElementById("catalog-country-filter");
    if (countrySelect && state.allWines.length > 0) {
        const countryCounts = {};
        state.allWines.forEach(w => {
            const c = w.country || "España";
            countryCounts[c] = (countryCounts[c] || 0) + 1;
        });
        const countries = Object.keys(countryCounts).sort();
        countrySelect.innerHTML = `<option value="">Todos los países (${countries.length})</option>` +
            countries.map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)} (${countryCounts[c]})</option>`).join("");
        countrySelect.value = state.catalogCountryFilter;
    }

    const select = document.getElementById("catalog-do-filter");
    if (!select) return;
    const pool = state.catalogCountryFilter
        ? state.allWines.filter(w => w.country === state.catalogCountryFilter)
        : state.allWines;
    const doCounts = {};
    pool.forEach(w => {
        doCounts[w.appellation] = (doCounts[w.appellation] || 0) + 1;
    });
    const dos = Object.keys(doCounts).sort();
    select.innerHTML = `<option value="">Todas las Denominaciones (${dos.length})</option>` +
        dos.map(d => `<option value="${escapeHtml(d)}">${escapeHtml(d)} (${doCounts[d]})</option>`).join("");
    select.value = state.catalogDoFilter;
}

export function resetCatalogFilters() {
    state.catalogSearchQuery = "";
    state.catalogCountryFilter = "";
    state.catalogDoFilter = "";
    state.catalogTypeFilter = "";
    state.catalogPriceFilter = "";
    state.catalogCurrentPage = 1;
    state.catalogExpandedGroups.clear();
    state.highlightedCatalogWineId = "";
    const searchEl = document.getElementById("catalog-search-input");
    const countryEl = document.getElementById("catalog-country-filter");
    const doEl = document.getElementById("catalog-do-filter");
    const priceEl = document.getElementById("catalog-price-filter");
    if (searchEl) searchEl.value = "";
    if (countryEl) countryEl.value = "";
    if (priceEl) priceEl.value = "";
    populateCatalogFilters();
    if (doEl) doEl.value = "";
    renderCatalogTypePills(state.allWines);
    renderWineCatalog();
}

export function matchesCatalogPriceBand(price, band) {
    if (!band) return true;
    if (band === "0-20") return price <= 20;
    if (band === "20-45") return price > 20 && price <= 45;
    if (band === "45-90") return price > 45 && price <= 90;
    if (band === "90+") return price > 90;
    return true;
}

function filterWinesBase(ignoreType = false) {
    const q = state.catalogSearchQuery.toLowerCase();
    return state.allWines.filter(w => {
        if (state.catalogCountryFilter && w.country !== state.catalogCountryFilter) return false;
        if (state.catalogDoFilter && w.appellation !== state.catalogDoFilter) return false;
        if (!ignoreType && state.catalogTypeFilter && w.wine_type !== state.catalogTypeFilter) return false;
        if (state.catalogPriceFilter && !matchesCatalogPriceBand(w.price_eur || 0, state.catalogPriceFilter)) return false;
        if (q) {
            const haystack = `${w.name} ${w.winery} ${w.appellation} ${w.country || ""} ${w.classification || ""} ${w.tagline || ""} ${w.tasting_notes || ""}`.toLowerCase();
            if (!haystack.includes(q)) return false;
        }
        return true;
    });
}

function sortCatalogWines(list) {
    return [...list].sort((a, b) => {
        if (state.catalogSortOrder === "price-desc") return b.price_eur - a.price_eur;
        if (state.catalogSortOrder === "vintage-desc") return b.vintage - a.vintage;
        if (state.catalogSortOrder === "name-asc") return a.name.localeCompare(b.name);
        if (state.catalogSortOrder === "country-do") {
            const cmpCountry = (a.country || "").localeCompare(b.country || "");
            if (cmpCountry !== 0) return cmpCountry;
            const cmpDo = (a.appellation || "").localeCompare(b.appellation || "");
            if (cmpDo !== 0) return cmpDo;
            return a.name.localeCompare(b.name);
        }
        return a.price_eur - b.price_eur;
    });
}

function renderCatalogTypePills(poolWithoutType) {
    const container = document.getElementById("catalog-type-filter");
    if (!container) return;
    const counts = {};
    poolWithoutType.forEach(w => {
        counts[w.wine_type] = (counts[w.wine_type] || 0) + 1;
    });
    const baseTypes = ["Red", "White", "Sparkling", "Rose", "Fortified", "Vermouth"];
    const extraTypes = Object.keys(counts).filter(t => !baseTypes.includes(t));
    const types = ["", ...baseTypes, ...extraTypes];

    container.innerHTML = types.map(t => {
        const label = t === "" ? "Todos" : translateWineType(t);
        const count = t === "" ? poolWithoutType.length : (counts[t] || 0);
        const isActive = state.catalogTypeFilter === t;
        const activeCls = isActive ? "is-active" : "bg-cream text-walnut hover:text-espresso";
        return `<button type="button" data-type="${escapeHtml(t)}" class="catalog-type-pill ${activeCls} px-2.5 py-1 rounded border border-espresso/15 cursor-pointer tabular-nums">${escapeHtml(label)} <span class="opacity-75">(${count})</span></button>`;
    }).join("");

    container.querySelectorAll(".catalog-type-pill").forEach(btn => {
        btn.addEventListener("click", () => {
            state.catalogTypeFilter = btn.getAttribute("data-type") || "";
            state.catalogCurrentPage = 1;
            renderWineCatalog();
        });
    });
}

function renderCatalogActiveChips() {
    const chipsEl = document.getElementById("catalog-active-chips");
    if (!chipsEl) return;
    const priceLabels = {
        "0-20": "Hasta 20 €",
        "20-45": "20 € - 45 €",
        "45-90": "45 € - 90 €",
        "90+": "Más de 90 €"
    };
    const chips = [];
    if (state.catalogSearchQuery) chips.push({ key: "search", label: `Búsqueda: «${state.catalogSearchQuery}»` });
    if (state.catalogCountryFilter) chips.push({ key: "country", label: `País: ${state.catalogCountryFilter}` });
    if (state.catalogDoFilter) chips.push({ key: "do", label: `D.O.: ${state.catalogDoFilter}` });
    if (state.catalogTypeFilter) chips.push({ key: "type", label: `Estilo: ${translateWineType(state.catalogTypeFilter)}` });
    if (state.catalogPriceFilter) chips.push({ key: "price", label: `Precio: ${priceLabels[state.catalogPriceFilter] || state.catalogPriceFilter}` });

    if (chips.length === 0) {
        chipsEl.classList.add("hidden");
        chipsEl.classList.remove("flex");
        chipsEl.innerHTML = "";
        return;
    }

    chipsEl.classList.remove("hidden");
    chipsEl.classList.add("flex");
    chipsEl.innerHTML = `<span class="text-walnut">Filtros activos:</span>` +
        chips.map(ch => `
            <button type="button" data-clear-chip="${escapeHtml(ch.key)}" class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded bg-cream border border-bordeaux/25 text-bordeaux hover:bg-bordeaux hover:text-cream transition cursor-pointer">
                <span>${escapeHtml(ch.label)}</span>
                <span aria-hidden="true">&times;</span>
            </button>
        `).join("");

    chipsEl.querySelectorAll("[data-clear-chip]").forEach(btn => {
        btn.addEventListener("click", () => {
            const key = btn.getAttribute("data-clear-chip");
            if (key === "search") {
                state.catalogSearchQuery = "";
                const el = document.getElementById("catalog-search-input");
                if (el) el.value = "";
            } else if (key === "country") {
                state.catalogCountryFilter = "";
                state.catalogDoFilter = "";
                populateCatalogFilters();
            } else if (key === "do") {
                state.catalogDoFilter = "";
                const el = document.getElementById("catalog-do-filter");
                if (el) el.value = "";
            } else if (key === "type") {
                state.catalogTypeFilter = "";
            } else if (key === "price") {
                state.catalogPriceFilter = "";
                const el = document.getElementById("catalog-price-filter");
                if (el) el.value = "";
            }
            state.catalogCurrentPage = 1;
            renderWineCatalog();
        });
    });
}

function buildWineCardHtml(w) {
    const isHighlighted = state.highlightedCatalogWineId && w.id === state.highlightedCatalogWineId;
    const s = w.sensory || { body: 5, acidity: 5, tannins: 5 };
    return `
        <article data-catalog-wine-id="${escapeHtml(w.id)}" class="bg-cream border ${isHighlighted ? "border-2 border-bordeaux ring-2 ring-bordeaux/20" : "border-espresso/15"} rounded p-5 flex flex-col justify-between gap-4 shadow-2xs hover:border-bordeaux/45 transition">
            <div class="space-y-2.5">
                <div class="flex items-center justify-between gap-2 text-[10px] font-mono">
                    <span class="text-bordeaux uppercase tracking-wider font-semibold truncate">${escapeHtml(w.country || "España")} · ${escapeHtml(w.appellation)}</span>
                    <span class="px-2 py-0.5 rounded bg-butter border border-espresso/10 text-walnut shrink-0">${escapeHtml(translateWineType(w.wine_type))} · ${escapeHtml(w.vintage)}</span>
                </div>
                <div class="flex justify-between items-baseline gap-2">
                    <h3 class="font-serif text-xl text-espresso leading-snug">${escapeHtml(w.name)}</h3>
                    <span class="font-mono text-sm font-semibold text-espresso tabular-nums shrink-0">${w.price_eur.toFixed(2)} €</span>
                </div>
                <p class="text-xs font-mono text-walnut">${escapeHtml(w.winery)}</p>
                <p class="font-serif italic text-sm text-bordeaux/90 leading-snug">«${escapeHtml(w.tagline || w.tasting_notes)}»</p>
                <p class="text-xs text-walnut line-clamp-2">${escapeHtml(w.tasting_notes)}</p>
            </div>

            <div class="space-y-3 pt-3 border-t border-espresso/10">
                <div class="flex items-center justify-between text-[10px] font-mono text-walnut tabular-nums">
                    <span>Cuerpo ${s.body.toFixed(1)} · Acidez ${s.acidity.toFixed(1)} · Taninos ${s.tannins.toFixed(1)}</span>
                    <span>${w.serving_temp_c.toFixed(0)} °C</span>
                </div>
                <div class="flex items-center gap-2">
                    <button type="button" data-action="add-cellar" data-wine-id="${escapeHtml(w.id)}" class="flex-1 py-1.5 px-3 bg-bordeaux text-cream text-[11px] font-mono rounded hover:bg-bordeaux/90 transition cursor-pointer">
                        + Añadir a Bodega
                    </button>
                    <button type="button" data-action="view-atlas" data-wine-id="${escapeHtml(w.id)}" class="py-1.5 px-2.5 bg-butter hover:bg-butter/80 text-espresso border border-espresso/15 text-[11px] font-mono rounded transition cursor-pointer">
                        Ver en Atlas →
                    </button>
                </div>
            </div>
        </article>
    `;
}

function buildWineCompactRowHtml(w) {
    const isHighlighted = state.highlightedCatalogWineId && w.id === state.highlightedCatalogWineId;
    const s = w.sensory || { body: 5, acidity: 5, tannins: 5 };
    return `
        <article data-catalog-wine-id="${escapeHtml(w.id)}" class="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition ${isHighlighted ? "bg-butter/90 ring-2 ring-inset ring-bordeaux/40" : "hover:bg-butter/40"}">
            <div class="min-w-0 flex-1 space-y-0.5">
                <div class="flex flex-wrap items-center gap-2">
                    <h3 class="font-serif text-lg text-espresso leading-tight">${escapeHtml(w.name)}</h3>
                    <span class="text-[10px] font-mono px-1.5 py-0.5 rounded bg-butter border border-espresso/10 text-walnut">${escapeHtml(translateWineType(w.wine_type))} · ${escapeHtml(w.vintage)}</span>
                    <span class="text-[10px] font-mono text-bordeaux uppercase tracking-wide">${escapeHtml(w.country || "España")} · ${escapeHtml(w.appellation)}</span>
                </div>
                <p class="text-xs text-walnut truncate">
                    <span class="font-mono">${escapeHtml(w.winery)}</span>
                    <span class="mx-1.5 opacity-40">·</span>
                    <span class="italic">«${escapeHtml(w.tagline || w.tasting_notes)}»</span>
                </p>
            </div>
            <div class="flex flex-wrap items-center gap-3 shrink-0">
                <span class="hidden lg:inline text-[10px] font-mono text-walnut tabular-nums">C ${s.body.toFixed(1)} · A ${s.acidity.toFixed(1)} · T ${s.tannins.toFixed(1)}</span>
                <span class="font-mono text-sm font-semibold text-espresso tabular-nums w-16 text-right">${w.price_eur.toFixed(2)} €</span>
                <button type="button" data-action="add-cellar" data-wine-id="${escapeHtml(w.id)}" class="py-1 px-2.5 bg-bordeaux text-cream text-[11px] font-mono rounded hover:bg-bordeaux/90 transition cursor-pointer">
                    + Bodega
                </button>
                <button type="button" data-action="view-atlas" data-wine-id="${escapeHtml(w.id)}" class="py-1 px-2 bg-butter hover:bg-butter/80 text-espresso border border-espresso/15 text-[11px] font-mono rounded transition cursor-pointer">
                    Atlas →
                </button>
            </div>
        </article>
    `;
}

function renderCatalogItemsCollection(items) {
    if (state.catalogViewMode === "compact") {
        return `<div class="bg-cream border border-espresso/15 rounded divide-y divide-espresso/10 overflow-hidden">${items.map(buildWineCompactRowHtml).join("")}</div>`;
    }
    return `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">${items.map(buildWineCardHtml).join("")}</div>`;
}

export function buildPaginationModel(currentPage, totalPages) {
    if (totalPages <= 7) {
        return Array.from({ length: totalPages }, (_, i) => i + 1);
    }
    const pages = [1];
    if (currentPage > 3) pages.push("…");
    const start = Math.max(2, currentPage - 1);
    const end = Math.min(totalPages - 1, currentPage + 1);
    for (let p = start; p <= end; p++) pages.push(p);
    if (currentPage < totalPages - 2) pages.push("…");
    pages.push(totalPages);
    return pages;
}

export function renderCatalogPaginationBar(totalFiltered, totalPages, startIdx, endIdx) {
    const nav = document.getElementById("catalog-pagination");
    if (!nav) return;
    if (state.catalogGroupMode !== "none" || totalFiltered === 0) {
        nav.classList.add("hidden");
        nav.classList.remove("flex");
        nav.innerHTML = "";
        return;
    }
    nav.classList.remove("hidden");
    nav.classList.add("flex");

    const pageTokens = buildPaginationModel(state.catalogCurrentPage, totalPages);
    const pageButtons = pageTokens.map(token => {
        if (token === "…") {
            return `<span class="px-1.5 text-walnut/70">…</span>`;
        }
        const isCur = token === state.catalogCurrentPage;
        return `<button type="button" data-page="${token}" class="catalog-page-btn ${isCur ? "is-active" : "bg-cream text-espresso hover:bg-butter"} min-w-[30px] h-7 px-2 rounded border border-espresso/15 cursor-pointer tabular-nums">${token}</button>`;
    }).join("");

    nav.innerHTML = `
        <div class="tabular-nums">
            Mostrando <strong>${startIdx + 1}-${endIdx}</strong> de <strong>${totalFiltered}</strong> referencias · Página ${state.catalogCurrentPage} de ${totalPages}
        </div>
        <div class="flex flex-wrap items-center gap-1.5">
            <button type="button" data-page="${state.catalogCurrentPage - 1}" ${state.catalogCurrentPage <= 1 ? "disabled" : ""} class="px-2.5 h-7 rounded border border-espresso/15 bg-cream text-espresso hover:bg-butter disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer">
                ← Anterior
            </button>
            ${pageButtons}
            <button type="button" data-page="${state.catalogCurrentPage + 1}" ${state.catalogCurrentPage >= totalPages ? "disabled" : ""} class="px-2.5 h-7 rounded border border-espresso/15 bg-cream text-espresso hover:bg-butter disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer">
                Siguiente →
            </button>
        </div>
    `;

    nav.querySelectorAll("[data-page]").forEach(btn => {
        btn.addEventListener("click", () => {
            const targetPage = parseInt(btn.getAttribute("data-page") || "1", 10);
            if (targetPage >= 1 && targetPage <= totalPages && targetPage !== state.catalogCurrentPage) {
                state.catalogCurrentPage = targetPage;
                renderWineCatalog();
                document.getElementById("catalog-section")?.scrollIntoView({ behavior: "smooth", block: "start" });
            }
        });
    });
}

function bindCatalogCardActions(container) {
    container.querySelectorAll('button[data-action="add-cellar"]').forEach(btn => {
        btn.addEventListener("click", () => {
            state.actions.quickAddWineToCellar(btn.getAttribute("data-wine-id"), "Catálogo");
        });
    });
    container.querySelectorAll('button[data-action="view-atlas"]').forEach(btn => {
        btn.addEventListener("click", () => {
            state.actions.bridgeWineToAtlas(btn.getAttribute("data-wine-id"));
        });
    });
}

export function renderWineCatalog() {
    const grid = document.getElementById("catalog-wines-grid");
    const countEl = document.getElementById("catalog-count-label");
    const resetBtn = document.getElementById("btn-catalog-reset");
    const groupToolbar = document.getElementById("catalog-group-toolbar");
    const groupSummary = document.getElementById("catalog-group-summary");
    const pageSizeSel = document.getElementById("catalog-page-size");
    if (!grid) return;

    const poolWithoutType = filterWinesBase(true);
    renderCatalogTypePills(poolWithoutType);
    renderCatalogActiveChips();

    const filtered = sortCatalogWines(filterWinesBase(false));

    if (countEl) {
        countEl.textContent = `Mostrando ${filtered.length} de ${state.allWines.length} vinos`;
    }
    if (resetBtn) {
        const hasFilter = Boolean(state.catalogSearchQuery || state.catalogCountryFilter || state.catalogDoFilter || state.catalogTypeFilter || state.catalogPriceFilter || state.highlightedCatalogWineId);
        resetBtn.classList.toggle("hidden", !hasFilter);
    }
    if (pageSizeSel) {
        pageSizeSel.disabled = state.catalogGroupMode !== "none";
        pageSizeSel.classList.toggle("opacity-50", state.catalogGroupMode !== "none");
    }

    if (filtered.length === 0) {
        grid.className = "block";
        if (groupToolbar) {
            groupToolbar.classList.add("hidden");
            groupToolbar.classList.remove("flex");
        }
        renderCatalogPaginationBar(0, 1, 0, 0);
        grid.innerHTML = `
            <div class="bg-butter/50 border border-espresso/15 rounded p-8 text-center space-y-3">
                <p class="font-serif text-xl text-espresso">No encontramos etiquetas con estos filtros</p>
                <p class="text-xs text-walnut">Prueba limpiando la búsqueda o combinando otros criterios de país, tipo o precio.</p>
                <button type="button" onclick="resetCatalogFilters()" class="px-4 py-2 bg-bordeaux text-cream text-xs font-mono rounded cursor-pointer">
                    Restablecer Catálogo
                </button>
            </div>
        `;
        return;
    }

    if (state.catalogGroupMode !== "none") {
        const groupsMap = new Map();
        filtered.forEach(w => {
            const key = state.catalogGroupMode === "country" ? (w.country || "España") : (w.appellation || "Sin D.O.");
            if (!groupsMap.has(key)) groupsMap.set(key, []);
            groupsMap.get(key).push(w);
        });
        const groupKeys = Array.from(groupsMap.keys()).sort((a, b) => a.localeCompare(b));

        if (state.highlightedCatalogWineId) {
            const hw = filtered.find(w => w.id === state.highlightedCatalogWineId);
            if (hw) {
                const hKey = state.catalogGroupMode === "country" ? (hw.country || "España") : (hw.appellation || "Sin D.O.");
                state.catalogExpandedGroups.add(hKey);
            }
        } else if (state.catalogExpandedGroups.size === 0 && groupKeys.length > 0) {
            state.catalogExpandedGroups.add(groupKeys[0]);
        }

        if (groupToolbar) {
            groupToolbar.classList.remove("hidden");
            groupToolbar.classList.add("flex");
        }
        if (groupSummary) {
            const labelKind = state.catalogGroupMode === "country" ? "países" : "denominaciones";
            groupSummary.textContent = `${groupKeys.length} ${labelKind} · ${filtered.length} referencias`;
        }

        grid.className = "space-y-3";
        grid.innerHTML = groupKeys.map(key => {
            const items = groupsMap.get(key) || [];
            const isOpen = state.catalogExpandedGroups.has(key);
            const prices = items.map(x => x.price_eur || 0);
            const minP = Math.min(...prices).toFixed(0);
            const maxP = Math.max(...prices).toFixed(0);
            const bodyHtml = isOpen ? `<div class="p-4 border-t border-espresso/12 bg-butter/20">${renderCatalogItemsCollection(items)}</div>` : "";
            return `
                <section data-group-key="${escapeHtml(key)}" class="catalog-group-section bg-cream border border-espresso/15 rounded overflow-hidden">
                    <button type="button" data-toggle-group="${escapeHtml(key)}" class="w-full px-4 py-3 bg-butter/55 hover:bg-butter/85 flex flex-wrap items-center justify-between gap-3 text-left transition cursor-pointer">
                        <div class="flex items-center gap-2.5">
                            <span class="font-serif text-xl text-espresso">${escapeHtml(key)}</span>
                            <span class="px-2 py-0.5 text-[10px] font-mono rounded bg-cream border border-espresso/12 text-bordeaux font-medium tabular-nums">${items.length} vinos</span>
                        </div>
                        <div class="flex items-center gap-3 text-xs font-mono text-walnut tabular-nums">
                            <span>${minP} € - ${maxP} €</span>
                            <span class="text-bordeaux transform transition-transform duration-150 ${isOpen ? "rotate-180" : ""}">▾</span>
                        </div>
                    </button>
                    ${bodyHtml}
                </section>
            `;
        }).join("");

        grid.querySelectorAll("[data-toggle-group]").forEach(btn => {
            btn.addEventListener("click", () => {
                const key = btn.getAttribute("data-toggle-group");
                if (!key) return;
                state.catalogExpandedGroups.delete("__NONE__");
                if (state.catalogExpandedGroups.has(key)) state.catalogExpandedGroups.delete(key);
                else state.catalogExpandedGroups.add(key);
                renderWineCatalog();
            });
        });
        bindCatalogCardActions(grid);
        renderCatalogPaginationBar(0, 1, 0, 0);
        return;
    }

    if (groupToolbar) {
        groupToolbar.classList.add("hidden");
        groupToolbar.classList.remove("flex");
    }

    const totalPages = Math.max(1, Math.ceil(filtered.length / state.catalogPageSize));
    if (state.highlightedCatalogWineId) {
        const hiIdx = filtered.findIndex(w => w.id === state.highlightedCatalogWineId);
        if (hiIdx >= 0) {
            state.catalogCurrentPage = Math.floor(hiIdx / state.catalogPageSize) + 1;
        }
    }
    if (state.catalogCurrentPage > totalPages) state.catalogCurrentPage = totalPages;
    if (state.catalogCurrentPage < 1) state.catalogCurrentPage = 1;

    const startIdx = (state.catalogCurrentPage - 1) * state.catalogPageSize;
    const endIdx = Math.min(filtered.length, startIdx + state.catalogPageSize);
    const pageItems = filtered.slice(startIdx, endIdx);

    grid.className = "block";
    grid.innerHTML = renderCatalogItemsCollection(pageItems);
    bindCatalogCardActions(grid);
    renderCatalogPaginationBar(filtered.length, totalPages, startIdx, endIdx);
}
