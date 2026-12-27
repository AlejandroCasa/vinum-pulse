/** Diseñador Interactivo de Veladas & Carta Imprimible A4 (Tab 3). */

import {
    escapeHtml,
    getCategoryForDish,
    showToast,
    state
} from "./api.js";
import { renderPrintableProgressionSvg, renderProgressionChart } from "./charts.js";

export const PLANNER_COURSE_TYPES = [
    { value: "Aperitivo", categories: ["Tapas y Pintxos", "Embutidos y Quesos"], defaultDish: "gilda-antxoa-piparra" },
    { value: "Entrante", categories: ["Entrantes y Cuchara", "Ensaladas y Huerta"], defaultDish: "salmorejo-cordobes" },
    { value: "Pescado / Marisco", categories: ["Pescados y Mariscos"], defaultDish: "rodaballo-brasa" },
    { value: "Pasta / Arroz", categories: ["Pasta", "Arroces"], defaultDish: "tagliatelle-al-tartufo" },
    { value: "Principal", categories: ["Carnes y Caza", "Platos Vegetarianos y Setas"], defaultDish: "chuleton-brasa" },
    { value: "Quesos", categories: ["Embutidos y Quesos"], defaultDish: "queso-manchego" },
    { value: "Postre", categories: ["Postres y Dulces"], defaultDish: "tarta-queso-idiazabal" }
];

const PLANNER_EXTRA_SEQUENCE = ["Aperitivo", "Pescado / Marisco", "Pasta / Arroz", "Quesos"];

let plannerCourses = [
    { course_type: "Entrante", dish_id: "salmorejo-cordobes", shareWithPrev: false },
    { course_type: "Principal", dish_id: "chuleton-brasa", shareWithPrev: false },
    { course_type: "Postre", dish_id: "queso-manchego", shareWithPrev: false }
];

export function getPlannerBottleGroups() {
    const groups = [];
    let current = [];
    plannerCourses.forEach((c, idx) => {
        if (idx === 0 || !c.shareWithPrev) {
            if (current.length > 0) groups.push(current);
            current = [idx];
        } else {
            current.push(idx);
        }
    });
    if (current.length > 0) groups.push(current);
    return groups;
}

export function buildCourseGroupsPayload() {
    const groups = getPlannerBottleGroups();
    if (!groups.some(g => g.length > 1)) return null;
    return groups.map(indices => ({
        group_label: indices.length > 1
            ? `Vino Compartido · Pases ${indices.map(i => i + 1).join(" & ")}`
            : null,
        course_indices: indices
    }));
}

function inferCourseTypeForCategory(cat) {
    if (cat === "Tapas y Pintxos") return "Aperitivo";
    if (cat === "Entrantes y Cuchara" || cat === "Ensaladas y Huerta") return "Entrante";
    if (cat === "Pescados y Mariscos") return "Pescado / Marisco";
    if (cat === "Pasta" || cat === "Arroces") return "Pasta / Arroz";
    if (cat === "Embutidos y Quesos") return "Quesos";
    if (cat === "Postres y Dulces") return "Postre";
    return "Principal";
}

function getDefaultDishForCourseType(courseType) {
    const spec = PLANNER_COURSE_TYPES.find(t => t.value === courseType);
    if (spec && state.allDishes.some(d => d.id === spec.defaultDish)) return spec.defaultDish;
    const preferredSet = new Set(spec ? spec.categories : []);
    const match = state.allDishes.find(d => preferredSet.has(getCategoryForDish(d)));
    return match ? match.id : (state.allDishes[0]?.id || "chuleton-brasa");
}

export function syncPlannerBudgetControls() {
    const count = plannerCourses.length;
    const bottleCount = getPlannerBottleGroups().length;
    const badge = document.getElementById("plan-courses-count-badge");
    if (badge) {
        badge.textContent = `${count} Pases · ${bottleCount} ${bottleCount === 1 ? "Botella" : "Botellas"}`;
    }
    const btnGen = document.getElementById("btn-generate-menu-plan");
    if (btnGen) btnGen.textContent = `Diseñar Velada de ${count} Pases`;
    const budgetLabel = document.getElementById("plan-budget-label");
    if (budgetLabel) {
        budgetLabel.textContent = `Presupuesto total de la velada (${bottleCount} ${bottleCount === 1 ? "botella" : "botellas"})`;
    }
    const addBtn = document.getElementById("btn-add-course");
    if (addBtn) {
        addBtn.disabled = count >= 7;
        addBtn.classList.toggle("opacity-40", count >= 7);
        addBtn.classList.toggle("cursor-not-allowed", count >= 7);
    }
    const slider = document.getElementById("plan-budget-slider");
    const valLabel = document.getElementById("plan-budget-value");
    if (slider && valLabel) {
        const minSuggested = bottleCount * 10;
        if (parseFloat(slider.value) < minSuggested) {
            const bumped = Math.min(500, Math.ceil(minSuggested / 5) * 5);
            slider.value = bumped;
            valLabel.textContent = `${bumped} €`;
        }
    }
}

export function syncPlannerForcedCourseOptions() {
    const courseSel = document.getElementById("plan-forced-wine-course");
    if (!courseSel) return;
    if (
        state.plannerForcedWineCourseIdx !== "" &&
        parseInt(state.plannerForcedWineCourseIdx, 10) >= plannerCourses.length
    ) {
        state.plannerForcedWineCourseIdx = "";
    }
    const opts = [
        `<option value="">Mejor pase automático (sumiller)</option>`,
        ...plannerCourses.map((c, idx) => {
            const dish = state.allDishes.find(d => d.id === c.dish_id);
            const dishLabel = dish ? ` — ${dish.name}` : "";
            const selected = String(idx) === String(state.plannerForcedWineCourseIdx) ? "selected" : "";
            return `<option value="${idx}" ${selected}>${idx + 1}.º Pase · ${escapeHtml(c.course_type)}${escapeHtml(dishLabel)}</option>`;
        })
    ];
    courseSel.innerHTML = opts.join("");
    courseSel.disabled = !state.plannerForcedWineId;
}

function updatePlannerFilterResetButton() {
    const resetBtn = document.getElementById("btn-plan-reset-filters");
    if (!resetBtn) return;
    const hasFilter = Boolean(state.plannerPreferredAppellation || state.plannerForcedWineId);
    resetBtn.classList.toggle("hidden", !hasFilter);
}

export function populatePlannerWineFilters() {
    const regionSel = document.getElementById("plan-region-filter");
    if (regionSel && state.allRegions.length > 0) {
        const byCountry = new Map();
        state.allRegions.forEach(r => {
            const c = r.country || "España";
            if (!byCountry.has(c)) byCountry.set(c, []);
            byCountry.get(c).push(r);
        });
        const countryOrder = ["España", "Francia", "Italia", "Inglaterra"];
        const orderedCountries = [
            ...countryOrder.filter(c => byCountry.has(c)),
            ...[...byCountry.keys()].filter(c => !countryOrder.includes(c)).sort()
        ];
        const groupsHtml = orderedCountries.map(country => {
            const items = byCountry.get(country)
                .slice()
                .sort((a, b) => a.appellation.localeCompare(b.appellation, "es"));
            const opts = items.map(r => {
                const selected = r.appellation === state.plannerPreferredAppellation ? "selected" : "";
                return `<option value="${escapeHtml(r.appellation)}" ${selected}>${escapeHtml(r.appellation)} (${r.wine_count} vinos)</option>`;
            }).join("");
            return `<optgroup label="${escapeHtml(country)}">${opts}</optgroup>`;
        }).join("");
        regionSel.innerHTML = `<option value="">Todas las regiones (Europa)</option>${groupsHtml}`;
    }

    populatePlannerForcedWineSelect();
    syncPlannerForcedCourseOptions();
    updatePlannerFilterResetButton();
}

export function populatePlannerForcedWineSelect() {
    const wineSel = document.getElementById("plan-forced-wine-select");
    if (!wineSel || state.allWines.length === 0) return;

    const query = (state.plannerForcedWineQuery || "").trim().toLowerCase();
    const selectedId = state.plannerForcedWineId || "";
    const filtered = state.allWines.filter(w => {
        if (w.id === selectedId) return true;
        if (!query) return true;
        const hay = `${w.name} ${w.winery} ${w.appellation} ${w.country} ${w.vintage}`.toLowerCase();
        return hay.includes(query);
    }).slice().sort((a, b) => a.name.localeCompare(b.name, "es"));

    const renderOpt = (w) => {
        const selected = w.id === selectedId ? "selected" : "";
        return `<option value="${escapeHtml(w.id)}" ${selected}>${escapeHtml(w.name)} (${escapeHtml(w.vintage)}) · ${escapeHtml(w.appellation)} · ${(w.price_eur || 0).toFixed(2)} €</option>`;
    };

    let optionsHtml = `<option value="">Sin vino forzado (selección libre)</option>`;
    if (state.plannerPreferredAppellation && !query) {
        const inRegion = filtered.filter(w => w.appellation === state.plannerPreferredAppellation);
        const others = filtered.filter(w => w.appellation !== state.plannerPreferredAppellation);
        if (inRegion.length > 0) {
            optionsHtml += `<optgroup label="★ ${escapeHtml(state.plannerPreferredAppellation)}">${inRegion.map(renderOpt).join("")}</optgroup>`;
        }
        if (others.length > 0) {
            optionsHtml += `<optgroup label="Resto del catálogo">${others.map(renderOpt).join("")}</optgroup>`;
        }
    } else {
        optionsHtml += filtered.map(renderOpt).join("");
    }
    wineSel.innerHTML = optionsHtml;
    updatePlannerFilterResetButton();
}

export function resetPlannerWineFilters() {
    state.plannerPreferredAppellation = "";
    state.plannerForcedWineId = "";
    state.plannerForcedWineCourseIdx = "";
    state.plannerForcedWineQuery = "";
    const searchEl = document.getElementById("plan-forced-wine-search");
    if (searchEl) searchEl.value = "";
    populatePlannerWineFilters();
    generateMenuPlan();
}

function buildDishOptionsForCourseType(courseType, selectedId) {
    const spec = PLANNER_COURSE_TYPES.find(t => t.value === courseType);
    const preferredSet = new Set(spec ? spec.categories : []);
    const preferred = state.allDishes.filter(d => preferredSet.has(getCategoryForDish(d)));
    const others = state.allDishes.filter(d => !preferredSet.has(getCategoryForDish(d)));
    const optHtml = (list) => list.map(d =>
        `<option value="${escapeHtml(d.id)}" ${d.id === selectedId ? "selected" : ""}>${escapeHtml(d.name)} (${escapeHtml(d.category)})</option>`
    ).join("");
    return `<optgroup label="Recomendados para ${escapeHtml(courseType)}">${optHtml(preferred)}</optgroup>` +
        `<optgroup label="Toda La Carte">${optHtml(others)}</optgroup>`;
}

export function renderPlannerCourses() {
    const container = document.getElementById("plan-courses-builder");
    if (!container || state.allDishes.length === 0) return;

    syncPlannerBudgetControls();
    const canRemove = plannerCourses.length > 3;
    const groups = getPlannerBottleGroups();
    const courseToGroup = {};
    groups.forEach((indices, gIdx) => {
        indices.forEach(ci => {
            courseToGroup[ci] = { groupNum: gIdx + 1, size: indices.length };
        });
    });

    container.innerHTML = plannerCourses.map((course, idx) => {
        const typeOpts = PLANNER_COURSE_TYPES.map(t =>
            `<option value="${escapeHtml(t.value)}" ${t.value === course.course_type ? "selected" : ""}>${escapeHtml(t.value)}</option>`
        ).join("");
        const dishOpts = buildDishOptionsForCourseType(course.course_type, course.dish_id);
        const gInfo = courseToGroup[idx] || { groupNum: idx + 1, size: 1 };
        const isShared = gInfo.size > 1;
        const toggleBtn = idx > 0
            ? `<button type="button" data-toggle-group-prev="${idx}" class="btn-toggle-group-prev w-full py-1 px-2 rounded border text-[10px] font-mono transition cursor-pointer ${course.shareWithPrev ? "border-bordeaux bg-bordeaux/10 text-bordeaux font-medium" : "border-espresso/15 bg-butter/40 text-walnut hover:border-bordeaux hover:text-bordeaux"}">${course.shareWithPrev ? `✓ Comparte botella con Pase ${idx} (separar)` : `↺ Compartir botella con Pase ${idx}`}</button>`
            : `<div class="text-[10px] font-mono text-walnut/80 py-1">${isShared ? `Botella ${gInfo.groupNum} compartida (${gInfo.size} pases)` : "Apertura de velada"}</div>`;

        return `
            <div class="bg-cream/90 border ${isShared ? "border-bordeaux/45 ring-1 ring-bordeaux/15" : "border-espresso/15"} rounded p-3.5 space-y-2.5" data-course-index="${idx}">
                <div class="flex items-center justify-between gap-2">
                    <div class="flex items-center gap-1.5">
                        <span class="text-xs font-mono text-bordeaux uppercase tracking-wide font-semibold">${idx + 1}.º Pase</span>
                        ${isShared ? `<span class="text-[9px] font-mono px-1.5 py-0.5 rounded bg-bordeaux text-cream">Botella ${gInfo.groupNum}</span>` : ""}
                    </div>
                    ${canRemove ? `<button type="button" data-remove-course="${idx}" class="btn-remove-course text-[11px] font-mono text-walnut hover:text-bordeaux px-1.5 py-0.5 rounded border border-espresso/15 cursor-pointer" title="Quitar pase">&times; Quitar</button>` : `<span class="text-[10px] font-mono text-walnut/70">Pase base</span>`}
                </div>
                <div class="space-y-1">
                    <label class="block text-[10px] font-mono text-walnut uppercase tracking-wide">Tipo de plato</label>
                    <select data-course-type-idx="${idx}" class="plan-course-type-select w-full bg-butter/50 border border-espresso/20 rounded px-2.5 py-1.5 text-xs font-mono text-espresso focus:border-bordeaux focus:ring-0">
                        ${typeOpts}
                    </select>
                </div>
                <div class="space-y-1">
                    <label class="block text-[10px] font-mono text-walnut uppercase tracking-wide">Plato de La Carte</label>
                    <select data-course-dish-idx="${idx}" class="plan-course-dish-select w-full bg-cream border border-espresso/20 rounded p-2 text-sm font-serif text-espresso focus:border-bordeaux focus:ring-0">
                        ${dishOpts}
                    </select>
                </div>
                <div class="pt-1 border-t border-espresso/10">
                    ${toggleBtn}
                </div>
            </div>
        `;
    }).join("");

    container.querySelectorAll(".plan-course-type-select").forEach(sel => {
        sel.addEventListener("change", (e) => {
            const idx = parseInt(sel.getAttribute("data-course-type-idx"), 10);
            const newType = e.target.value;
            plannerCourses[idx].course_type = newType;
            plannerCourses[idx].dish_id = getDefaultDishForCourseType(newType);
            renderPlannerCourses();
            generateMenuPlan();
        });
    });

    container.querySelectorAll(".plan-course-dish-select").forEach(sel => {
        sel.addEventListener("change", (e) => {
            const idx = parseInt(sel.getAttribute("data-course-dish-idx"), 10);
            plannerCourses[idx].dish_id = e.target.value;
            syncPlannerForcedCourseOptions();
            generateMenuPlan();
        });
    });

    container.querySelectorAll(".btn-remove-course").forEach(btn => {
        btn.addEventListener("click", () => {
            const idx = parseInt(btn.getAttribute("data-remove-course"), 10);
            removePlannerCourse(idx);
        });
    });

    container.querySelectorAll(".btn-toggle-group-prev").forEach(btn => {
        btn.addEventListener("click", () => {
            const idx = parseInt(btn.getAttribute("data-toggle-group-prev"), 10);
            if (idx > 0 && plannerCourses[idx]) {
                plannerCourses[idx].shareWithPrev = !plannerCourses[idx].shareWithPrev;
                renderPlannerCourses();
                generateMenuPlan();
            }
        });
    });

    syncPlannerForcedCourseOptions();
}

export function addPlannerCourse() {
    if (plannerCourses.length >= 7) return;
    const nextType = PLANNER_EXTRA_SEQUENCE[(plannerCourses.length - 3) % PLANNER_EXTRA_SEQUENCE.length] || "Principal";
    const newCourse = {
        course_type: nextType,
        dish_id: getDefaultDishForCourseType(nextType),
        shareWithPrev: false
    };
    const insertAt = Math.max(1, plannerCourses.length - 1);
    plannerCourses.splice(insertAt, 0, newCourse);
    const slider = document.getElementById("plan-budget-slider");
    const valLabel = document.getElementById("plan-budget-value");
    if (slider && valLabel) {
        const updated = Math.min(500, parseFloat(slider.value) + 35);
        slider.value = updated;
        valLabel.textContent = `${updated} €`;
    }
    renderPlannerCourses();
    generateMenuPlan();
    showToast(`Pase añadido (${plannerCourses.length} platos en la velada)`);
}

export function removePlannerCourse(idx) {
    if (plannerCourses.length <= 3) return;
    plannerCourses.splice(idx, 1);
    if (plannerCourses[0]) plannerCourses[0].shareWithPrev = false;
    renderPlannerCourses();
    generateMenuPlan();
}

export function bridgePairingToVeladas() {
    const dish = state.allDishes.find(d => d.id === state.selectedDishId);
    if (!dish) return;
    const cat = getCategoryForDish(dish);
    const inferredType = inferCourseTypeForCategory(cat);

    let targetIdx = 1;
    if (inferredType === "Aperitivo" || inferredType === "Entrante") {
        targetIdx = 0;
    } else if (inferredType === "Quesos" || inferredType === "Postre") {
        targetIdx = plannerCourses.length - 1;
    }

    if (plannerCourses[targetIdx]) {
        plannerCourses[targetIdx] = {
            course_type: inferredType,
            dish_id: dish.id,
            shareWithPrev: plannerCourses[targetIdx].shareWithPrev || false
        };
    }
    renderPlannerCourses();

    const singleBudget = parseFloat(document.getElementById("budget-slider")?.value || "50");
    const smartTotalBudget = Math.min(500, Math.max(45, Math.round((singleBudget * getPlannerBottleGroups().length * 0.85) / 5) * 5));
    const planSlider = document.getElementById("plan-budget-slider");
    const planVal = document.getElementById("plan-budget-value");
    if (planSlider && planVal) {
        planSlider.value = smartTotalBudget;
        planVal.textContent = `${smartTotalBudget} €`;
    }

    state.actions.switchTab("veladas", true);
    generateMenuPlan();
    showToast(`Velada adaptada con "${dish.name}" (${smartTotalBudget} € total)`);
}

export function bridgeBottleToVeladas(wineId, dishId = null) {
    if (!wineId) return;
    const wine = state.allWines.find(w => w.id === wineId);
    state.plannerForcedWineId = wineId;
    state.plannerForcedWineCourseIdx = "";
    state.plannerForcedWineQuery = "";
    state.plannerPreferredAppellation = "";
    const searchEl = document.getElementById("plan-forced-wine-search");
    if (searchEl) searchEl.value = "";

    if (dishId && state.allDishes.some(d => d.id === dishId)) {
        const dish = state.allDishes.find(d => d.id === dishId);
        const inferredType = inferCourseTypeForCategory(getCategoryForDish(dish));
        const targetIdx = (inferredType === "Aperitivo" || inferredType === "Entrante")
            ? 0
            : ((inferredType === "Quesos" || inferredType === "Postre") ? plannerCourses.length - 1 : 1);
        if (plannerCourses[targetIdx]) {
            plannerCourses[targetIdx] = {
                course_type: inferredType,
                dish_id: dishId,
                shareWithPrev: plannerCourses[targetIdx].shareWithPrev || false
            };
        }
    }

    const planSlider = document.getElementById("plan-budget-slider");
    const planVal = document.getElementById("plan-budget-value");
    if (planSlider && planVal && wine) {
        const bottleCount = getPlannerBottleGroups().length;
        const needed = Math.ceil((wine.price_eur + (bottleCount - 1) * 18) / 5) * 5;
        if (parseFloat(planSlider.value) < needed) {
            const bumped = Math.min(500, needed);
            planSlider.value = bumped;
            planVal.textContent = `${bumped} €`;
        }
    }

    renderPlannerCourses();
    populatePlannerWineFilters();
    state.actions.switchTab("veladas", true);
    generateMenuPlan();
    showToast(`Velada diseñada alrededor de "${wine ? wine.name : wineId}"`);
}

export function populatePlannerSelects() {
    if (state.allDishes.length === 0) return;
    plannerCourses = plannerCourses.map((c, idx) => ({
        course_type: c.course_type,
        dish_id: state.allDishes.some(d => d.id === c.dish_id) ? c.dish_id : getDefaultDishForCourseType(c.course_type),
        shareWithPrev: idx > 0 ? Boolean(c.shareWithPrev) : false
    }));
    renderPlannerCourses();
}

function showPlannerError(message) {
    const banner = document.getElementById("plan-error-banner");
    if (!banner) return;
    if (!message) {
        banner.textContent = "";
        banner.classList.add("hidden");
        return;
    }
    banner.textContent = message;
    banner.classList.remove("hidden");
}

export async function generateMenuPlan() {
    showPlannerError("");
    const budget = parseFloat(document.getElementById("plan-budget-slider")?.value || "110");
    const coursesPayload = plannerCourses.map(c => ({
        course_type: c.course_type,
        dish_id: c.dish_id
    }));
    const courseGroupsPayload = buildCourseGroupsPayload();

    const payload = {
        occasion: state.selectedOccasion,
        courses: coursesPayload,
        total_budget_eur: budget
    };
    if (courseGroupsPayload) {
        payload.course_groups = courseGroupsPayload;
    }
    if (state.plannerPreferredAppellation) {
        payload.preferred_appellation = state.plannerPreferredAppellation;
    }
    if (state.plannerForcedWineId) {
        payload.forced_wine_id = state.plannerForcedWineId;
        if (state.plannerForcedWineCourseIdx !== "") {
            payload.forced_wine_course_index = parseInt(state.plannerForcedWineCourseIdx, 10);
        }
    }

    try {
        const res = await fetch("/api/v1/pairings/menu-plan", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        if (res.ok) {
            const data = await res.json();
            state.lastGeneratedMenuPlan = data;
            renderMenuPlanResults(data);
            return;
        }
        const errBody = await res.json().catch(() => ({}));
        const detail = typeof errBody.detail === "string"
            ? errBody.detail
            : "No se pudo diseñar la velada con las restricciones actuales. Prueba a subir el presupuesto, agrupar pases o cambiar de región.";
        showPlannerError(detail);
        return;
    } catch (err) {
        console.warn("Endpoint /api/v1/pairings/menu-plan no disponible:", err);
    }

    const fallbackData = buildLocalMenuPlan(state.selectedOccasion, coursesPayload);
    state.lastGeneratedMenuPlan = fallbackData;
    renderMenuPlanResults(fallbackData);
}

function buildLocalMenuPlan(occasion, coursesPayload) {
    const defaultWines = [
        { id: "gramona-imperial", name: "Gramona Imperial Brut Nature", winery: "Gramona", appellation: "Corpinnat", vintage: 2017, price_eur: 24.50, tagline: "Burbuja cremosa y acidez gastronómica.", sensory: { body: 5.5, acidity: 8.5, tannins: 1.5, fruit: 7.0, oak: 4.5 }, vintage_label: "En su cumbre hoy", vintage_color: "green", fridge: "2 horas en nevera (8 °C)", uncork: "Descorche directo", note: "Acidez viva que limpia el paladar." },
        { id: "vina-ardanza-reserva", name: "Viña Ardanza Reserva", winery: "La Rioja Alta, S.A.", appellation: "D.O.Ca. Rioja", vintage: 2017, price_eur: 34.00, tagline: "Elegancia clásica riojana de taninos sedosos.", sensory: { body: 7.5, acidity: 7.0, tannins: 7.5, fruit: 7.5, oak: 8.0 }, vintage_label: "Plenitud de guarda", vintage_color: "gold", fridge: "20 min en nevera (16 °C)", uncork: "Decantar 30 min", note: "Nervio tánico elegante para el plato principal." },
        { id: "la-panesa-fino", name: "Fino La Panesa Especial", winery: "Emilio Hidalgo", appellation: "D.O. Jerez-Xérès-Sherry", vintage: 2018, price_eur: 32.00, tagline: "Salinidad y almendra verde en bota.", sensory: { body: 6.5, acidity: 7.5, tannins: 2.0, fruit: 4.5, oak: 8.5 }, vintage_label: "Solera viva", vintage_color: "gold", fridge: "40 min en nevera (12 °C)", uncork: "Copa amplia", note: "Salinidad noble para quesos curados y cierre." }
    ];

    const builtCourses = (coursesPayload || []).map((c, idx) => {
        const dish = state.allDishes.find(d => d.id === c.dish_id) || { name: "Plato seleccionado", description: "" };
        const w = defaultWines[idx % defaultWines.length];
        return {
            course_number: idx + 1,
            course_type: c.course_type,
            course_title: `${idx + 1}.º Pase · ${c.course_type}`,
            dish: dish,
            wine: w,
            vintage_status_label: w.vintage_label,
            vintage_semaphore: w.vintage_color,
            fridge_tip: w.fridge,
            uncork_tip: w.uncork,
            sommelier_note: w.note,
            group_id: `group-${idx + 1}`,
            group_label: `${idx + 1}.º Pase · ${c.course_type}`,
            shared_with_courses: [idx + 1]
        };
    });

    const bottleGroups = builtCourses.map(c => ({
        group_id: c.group_id,
        group_label: c.group_label,
        course_numbers: [c.course_number],
        course_titles: [c.course_title],
        dish_names: [c.dish.name],
        wine: c.wine,
        compatibility_score: 95.0,
        fridge_tip: c.fridge_tip,
        uncork_tip: c.uncork_tip,
        vintage_semaphore: c.vintage_semaphore,
        vintage_status_label: c.vintage_status_label,
        sommelier_note: c.sommelier_note
    }));

    return {
        occasion: occasion,
        total_price_eur: builtCourses.reduce((acc, c) => acc + (c.wine.price_eur || 0), 0),
        total_bottles: bottleGroups.length,
        average_compatibility_score: 95.2,
        progression_valid: true,
        occasion_ambience_tip: "Copas finas preparadas por comensal y servicio pausado entre pases.",
        progression_summary: `Progresión armónica ascendente en ${builtCourses.length} pases.`,
        courses: builtCourses,
        bottle_groups: bottleGroups
    };
}

export function recalculatePrintOnePageScale() {
    const card = document.getElementById("printable-menu-card");
    const badge = document.getElementById("print-fit-status-badge");
    if (!card) return 1;

    if (!state.printFitOnePage) {
        card.style.removeProperty("--print-fit-scale");
        if (badge) {
            badge.textContent = "A4 · Flujo natural";
            badge.className = "text-[10px] font-mono px-2.5 py-1 rounded bg-cream border border-espresso/15 text-walnut tabular-nums";
        }
        return 1;
    }

    const a4SafeHeightPx = 940;
    const naturalHeight = card.scrollHeight;
    if (naturalHeight <= 0) return 1;

    const scale = naturalHeight > a4SafeHeightPx
        ? Math.max(0.50, Math.min(1, a4SafeHeightPx / naturalHeight))
        : 1;

    card.style.setProperty("--print-fit-scale", scale.toFixed(4));

    if (badge) {
        const pct = Math.round(scale * 100);
        badge.textContent = scale >= 0.995
            ? "A4 · 1 página (100%)"
            : `A4 · 1 página (${pct}%)`;
        badge.className = "text-[10px] font-mono px-2.5 py-1 rounded bg-sage/15 border border-sage/30 text-sage font-medium tabular-nums";
    }
    return scale;
}

export function syncPrintLayoutOptions() {
    const card = document.getElementById("printable-menu-card");
    const dynamicPageStyle = document.getElementById("dynamic-print-page-style");
    document.body.classList.toggle("print-fit-one-page-mode", state.printFitOnePage);
    if (card) {
        card.classList.toggle("print-fit-one-page", state.printFitOnePage);
        card.classList.toggle("print-hide-curve", !state.printIncludeCurve);
    }
    if (dynamicPageStyle) {
        dynamicPageStyle.textContent = state.printFitOnePage
            ? "@page { size: A4 portrait; margin: 10mm 12mm; }"
            : "@page { size: A4 portrait; margin: 14mm 16mm; }";
    }
    return recalculatePrintOnePageScale();
}

export function printMenuCard() {
    syncPrintLayoutOptions();
    window.print();
}

export function renderMenuPlanResults(data) {
    const totalPrice = data.total_price_eur || 0;
    const avgScore = data.average_compatibility_score || 95.0;
    const ambienceTip = data.occasion_ambience_tip || "Iluminación cálida y conversación sosegada.";
    const progressionSummary = data.progression_summary || "Progresión enológica armónica.";
    const courses = data.courses || [];
    const bottleGroups = (data.bottle_groups && data.bottle_groups.length > 0)
        ? data.bottle_groups
        : courses.map((c, idx) => ({
            group_id: c.group_id || `group-${idx + 1}`,
            group_label: c.group_label || c.course_title || `${idx + 1}.º Pase`,
            course_numbers: [c.course_number || idx + 1],
            course_titles: [c.course_title || `${idx + 1}.º Pase`],
            dish_names: [(c.dish && c.dish.name) || c.dish_name || "Plato seleccionado"],
            wine: c.wine,
            compatibility_score: c.compatibility_score || 95.0,
            fridge_tip: c.fridge_tip,
            uncork_tip: c.uncork_tip,
            vintage_semaphore: c.vintage_semaphore,
            vintage_status_label: c.vintage_status_label,
            sommelier_note: c.sommelier_note
        }));

    document.getElementById("plan-total-price").textContent = `${totalPrice.toFixed(2)} €`;
    document.getElementById("plan-avg-score").textContent = `${avgScore.toFixed(1)}%`;
    document.getElementById("plan-ambience-tip").textContent = `Ambiente: ${ambienceTip}`;
    document.getElementById("plan-progression-summary").textContent = progressionSummary;
    const addAllBtn = document.getElementById("btn-add-trio-cellar");
    if (addAllBtn) {
        addAllBtn.textContent = `+ Añadir ${bottleGroups.length} ${bottleGroups.length === 1 ? "botella" : "botellas"} a Bodega`;
    }
    const progTitle = document.getElementById("progression-chart-title");
    if (progTitle) {
        progTitle.textContent = `Curva de Progresión Sensorial (${courses.length} Pases · ${bottleGroups.length} ${bottleGroups.length === 1 ? "Botella" : "Botellas"})`;
    }
    const printSub = document.getElementById("print-card-subtitle");
    if (printSub) {
        printSub.textContent = `Maridaje enológico de ${courses.length} pases en ${bottleGroups.length} ${bottleGroups.length === 1 ? "botella" : "botellas"} preparado por el Sumiller de Vinum Pulse`;
    }

    renderProgressionChart(bottleGroups, data.progression_valid);
    renderPrintableProgressionSvg(bottleGroups, data.progression_valid);

    const coursesGrid = document.getElementById("plan-courses-grid");
    coursesGrid.innerHTML = bottleGroups.map((grp) => {
        const wine = grp.wine || {};
        const vintageLabel = grp.vintage_status_label || "En su cumbre hoy";
        const semaphore = grp.vintage_semaphore || "green";
        const isMulti = grp.dish_names.length > 1;
        const isForced = Boolean(data.forced_wine_id && wine.id === data.forced_wine_id);

        let badgeColorClass = "bg-sage/15 text-sage border-sage/30";
        if (semaphore === "gold") badgeColorClass = "bg-brass/15 text-brass border-brass/30";
        else if (semaphore === "amber") badgeColorClass = "bg-amber-100 text-amber-900 border-amber-300";

        const dishesHtml = grp.dish_names.map((dName, dIdx) => `
            <div class="space-y-0.5 ${dIdx > 0 ? "pt-1.5 border-t border-espresso/8" : ""}">
                ${isMulti ? `<div class="text-[10px] font-mono text-walnut uppercase">${escapeHtml(grp.course_titles[dIdx] || "")}</div>` : ""}
                <h4 class="font-serif text-xl text-espresso font-normal leading-tight">${escapeHtml(dName)}</h4>
            </div>
        `).join("");

        return `
            <div class="bg-cream border ${isForced ? "border-bordeaux ring-1 ring-bordeaux/25" : (isMulti ? "border-bordeaux/35" : "border-espresso/15")} rounded p-5 space-y-4 flex flex-col justify-between shadow-2xs">
                <div class="space-y-3">
                    <div class="flex items-center justify-between gap-2 border-b border-espresso/10 pb-2">
                        <div class="flex items-center gap-1.5 flex-wrap">
                            <span class="text-xs font-mono text-bordeaux uppercase tracking-wider font-semibold">${escapeHtml(grp.group_label)}</span>
                            ${isForced ? `<span class="text-[9px] font-mono px-1.5 py-0.5 rounded bg-bordeaux text-cream uppercase tracking-wide">★ Vino elegido</span>` : ""}
                        </div>
                        <span class="text-[10px] font-mono px-2 py-0.5 rounded border ${badgeColorClass} font-medium">
                            ${escapeHtml(vintageLabel)}
                        </span>
                    </div>
                    <div class="space-y-1.5">
                        ${dishesHtml}
                    </div>
                    <div class="pt-2 border-t border-espresso/8 space-y-1">
                        <div class="flex justify-between items-baseline gap-2">
                            <span class="font-serif text-lg text-bordeaux font-medium">${escapeHtml(wine.name || "")}</span>
                            <span class="font-mono text-xs text-espresso font-semibold tabular-nums shrink-0">${(wine.price_eur || 0).toFixed(2)} €</span>
                        </div>
                        <div class="text-xs font-mono text-walnut">
                            ${escapeHtml(wine.winery || "")} · ${escapeHtml(wine.appellation || "")} (${escapeHtml(wine.vintage || "")})
                        </div>
                        <p class="text-xs font-serif italic text-walnut/90 line-clamp-2 mt-1">«${escapeHtml(wine.tagline || wine.tasting_notes || "")}»</p>
                    </div>
                </div>

                <div class="space-y-2.5 pt-3 border-t border-espresso/10 text-xs">
                    <div class="bg-butter/60 rounded p-2.5 space-y-1.5 font-sans">
                        <div class="text-[11px] text-espresso/90 flex items-start gap-1.5">
                            <span class="shrink-0">❄️</span>
                            <span><strong>Nevera:</strong> ${escapeHtml(grp.fridge_tip || "Temperatura recomendada")}</span>
                        </div>
                        <div class="text-[11px] text-espresso/90 flex items-start gap-1.5">
                            <span class="shrink-0">🍾</span>
                            <span><strong>Descorche:</strong> ${escapeHtml(grp.uncork_tip || "Servicio directo")}</span>
                        </div>
                    </div>
                    <div class="flex items-center justify-between gap-2 pt-1">
                        <p class="text-[11px] text-walnut italic leading-relaxed line-clamp-2">${escapeHtml(grp.sommelier_note || "")}</p>
                        ${wine.id ? `<button type="button" data-course-wine-id="${escapeHtml(wine.id)}" class="btn-course-add-cellar shrink-0 px-2 py-1 text-[10px] font-mono rounded border border-bordeaux/30 text-bordeaux hover:bg-bordeaux hover:text-cream transition cursor-pointer">+ Bodega</button>` : ""}
                    </div>
                </div>
            </div>
        `;
    }).join("");

    coursesGrid.querySelectorAll(".btn-course-add-cellar").forEach(btn => {
        btn.addEventListener("click", () => {
            state.actions.quickAddWineToCellar(btn.getAttribute("data-course-wine-id"), "Velada");
        });
    });

    const printList = document.getElementById("print-courses-list");
    document.getElementById("print-card-title").textContent = data.printable_card_title || data.occasion || state.selectedOccasion;
    printList.innerHTML = bottleGroups.map((grp) => {
        const wine = grp.wine || {};
        const dishesBlock = grp.dish_names.map((dName, dIdx) => `
            <div class="space-y-0.5">
                ${grp.dish_names.length > 1 ? `<span class="text-[10px] font-mono text-walnut uppercase tracking-wide">${escapeHtml(grp.course_titles[dIdx] || "")}</span>` : ""}
                <h4 class="font-serif text-2xl text-espresso leading-snug">${escapeHtml(dName)}</h4>
            </div>
        `).join("");
        return `
            <div class="print-course-block pt-5 first:pt-0 space-y-2.5">
                <div class="print-course-heading flex items-baseline justify-between gap-3 text-xs font-mono text-bordeaux uppercase tracking-wider">
                    <span class="font-semibold">${escapeHtml(grp.group_label)}</span>
                    <span class="text-walnut">${escapeHtml(wine.appellation || "")} · Añada ${escapeHtml(wine.vintage || "")}</span>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-12 gap-3 items-baseline">
                    <div class="sm:col-span-7 space-y-1.5">
                        ${dishesBlock}
                    </div>
                    <div class="sm:col-span-5 sm:text-right space-y-0.5">
                        <span class="print-course-wine-name font-serif text-xl text-bordeaux font-normal block">${escapeHtml(wine.name || "")}</span>
                        <span class="text-xs font-mono text-walnut block">${escapeHtml(wine.winery || "")}</span>
                    </div>
                </div>
                <div class="flex flex-wrap justify-between items-baseline gap-2 text-xs font-mono text-walnut">
                    <span>${grp.dish_names.length > 1 ? "Maridaje compartido de la mesa" : "Maridaje individual del pase"}</span>
                    ${wine.glass_type ? `<span>Copa ${escapeHtml(wine.glass_type)}${wine.serving_temp_c ? ` · ${wine.serving_temp_c.toFixed(0)} °C` : ""}</span>` : ""}
                </div>
                <p class="print-course-note font-serif italic text-sm text-walnut/90">«${escapeHtml(wine.tagline || wine.tasting_notes || "")}»</p>
            </div>
        `;
    }).join("");
    requestAnimationFrame(() => syncPrintLayoutOptions());
}

export async function addCurrentMenuTrioToCellar() {
    if (!state.lastGeneratedMenuPlan) return;
    const entries = (state.lastGeneratedMenuPlan.bottle_groups && state.lastGeneratedMenuPlan.bottle_groups.length > 0)
        ? state.lastGeneratedMenuPlan.bottle_groups
        : (state.lastGeneratedMenuPlan.courses || []);
    let added = 0;
    for (const item of entries) {
        if (item.wine && item.wine.id) {
            const ok = await state.actions.postCellarAddition(item.wine.id, 1, item.wine.price_eur || 0, "Bodega Principal", `Velada: ${state.lastGeneratedMenuPlan.occasion}`, false);
            if (ok) added += 1;
        }
    }
    if (added > 0) {
        await state.actions.loadCellar();
        showToast(`${added} ${added === 1 ? "botella" : "botellas"} de la velada añadidas a Mi Bodega`, {
            actionLabel: "Ir a Mi Bodega →",
            onAction: () => state.actions.switchTab("bodega")
        });
    }
}
