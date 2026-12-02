/** Sensory 5D Radar Chart, Evening Progression Curve, and Print Vector SVG. */

import { escapeHtml, state } from "./api.js";

export function buildRadarConfig(target, wineSensory, wineLabel, targetLabel) {
    const labels = ["Cuerpo", "Acidez", "Taninos", "Fruta", "Madera"];
    const targetData = [target.body, target.acidity, target.tannins, target.fruit, target.oak];
    const wineData = [wineSensory.body, wineSensory.acidity, wineSensory.tannins, wineSensory.fruit, wineSensory.oak];

    return {
        type: "radar",
        data: {
            labels: labels,
            datasets: [
                {
                    label: wineLabel,
                    data: wineData,
                    backgroundColor: "rgba(107, 29, 40, 0.14)",
                    borderColor: "#6B1D28",
                    pointBackgroundColor: "#6B1D28",
                    pointBorderColor: "#F7F2E8",
                    borderWidth: 2
                },
                {
                    label: targetLabel,
                    data: targetData,
                    backgroundColor: "rgba(156, 111, 56, 0.12)",
                    borderColor: "#9C6F38",
                    pointBackgroundColor: "#9C6F38",
                    pointBorderColor: "#F7F2E8",
                    borderWidth: 1.5,
                    borderDash: [4, 3]
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    angleLines: { color: "rgba(35, 27, 22, 0.1)" },
                    grid: { color: "rgba(35, 27, 22, 0.1)" },
                    pointLabels: {
                        color: "#6A5A4F",
                        font: { family: '"Work Sans", sans-serif', size: 11, weight: "500" }
                    },
                    ticks: {
                        display: false,
                        min: 0,
                        max: 10,
                        stepSize: 2
                    },
                    suggestedMin: 0,
                    suggestedMax: 10
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    };
}

export function renderRadarChart(target, wineSensory) {
    const canvas = document.getElementById("radarChart");
    if (!canvas || typeof Chart === "undefined") return;
    const ctx = canvas.getContext("2d");
    if (state.radarChartInstance) state.radarChartInstance.destroy();
    state.radarChartInstance = new Chart(ctx, buildRadarConfig(target, wineSensory, "Vino Seleccionado", "Demanda del Plato"));
}

export function wrapChartLabel(text, maxLineChars = 22) {
    const clean = String(text || "").trim();
    if (!clean) return [];
    const words = clean.split(" ").filter(Boolean);
    const lines = [];
    let current = "";
    words.forEach(word => {
        if (!current) {
            current = word;
        } else if (`${current} ${word}`.length <= maxLineChars) {
            current = `${current} ${word}`;
        } else {
            lines.push(current);
            current = word;
        }
    });
    if (current) lines.push(current);
    return lines;
}

export function formatProgressionCourseLabel(entry, idx) {
    const nums = entry && Array.isArray(entry.course_numbers) && entry.course_numbers.length
        ? entry.course_numbers
        : [(entry && entry.course_number) || (idx + 1)];
    const stagePrefix = nums.length > 1
        ? `Pases ${nums.join("+")}`
        : (() => {
            const rawTitle = (entry && (entry.group_label || entry.course_title)) || `${nums[0]}.º Pase`;
            const shortStage = rawTitle.includes("·") ? rawTitle.split("·").pop().trim() : rawTitle;
            return `${nums[0]}.º Pase · ${shortStage}`;
        })();
    const wineName = (entry && entry.wine && entry.wine.name) ? entry.wine.name : "Vino seleccionado";
    return [stagePrefix, ...wrapChartLabel(wineName, 22)];
}

export function renderProgressionChart(entries, isValid) {
    const badge = document.getElementById("plan-progression-badge");
    if (badge) {
        badge.textContent = isValid !== false ? "Progresión Ascendente Óptima" : "Progresión de Contraste";
    }
    const canvas = document.getElementById("progressionChart");
    if (!canvas || typeof Chart === "undefined" || !entries || entries.length === 0) return;

    const labels = entries.map((c, idx) => formatProgressionCourseLabel(c, idx));
    const extract = (key) => entries.map(c => (c.wine && c.wine.sensory) ? c.wine.sensory[key] : 5.0);

    if (state.progressionChart) state.progressionChart.destroy();
    state.progressionChart = new Chart(canvas.getContext("2d"), {
        type: "line",
        data: {
            labels: labels,
            datasets: [
                { label: "Cuerpo", data: extract("body"), borderColor: "#6B1D28", backgroundColor: "rgba(107, 29, 40, 0.1)", tension: 0.35, borderWidth: 2.5, pointRadius: 4 },
                { label: "Acidez", data: extract("acidity"), borderColor: "#4F5D47", backgroundColor: "rgba(79, 93, 71, 0.1)", tension: 0.35, borderWidth: 2, pointRadius: 4 },
                { label: "Taninos", data: extract("tannins"), borderColor: "#231B16", borderDash: [4, 3], tension: 0.35, borderWidth: 1.8, pointRadius: 3.5 },
                { label: "Madera", data: extract("oak"), borderColor: "#9C6F38", tension: 0.35, borderWidth: 1.8, pointRadius: 3.5 }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            layout: {
                padding: { top: 10, left: 28, right: 28, bottom: 6 }
            },
            scales: {
                y: {
                    min: 0,
                    max: 10,
                    ticks: { stepSize: 2, color: "#6A5A4F", font: { family: '"JetBrains Mono"', size: 10 } },
                    grid: { color: "rgba(35, 27, 22, 0.08)" }
                },
                x: {
                    offset: true,
                    ticks: {
                        autoSkip: false,
                        maxRotation: 0,
                        minRotation: 0,
                        padding: 8,
                        color: "#231B16",
                        font: { family: '"Work Sans", sans-serif', size: 11, weight: "500" }
                    },
                    grid: { display: false }
                }
            },
            plugins: {
                legend: {
                    position: "bottom",
                    labels: { boxWidth: 10, padding: 14, color: "#6A5A4F", font: { family: '"JetBrains Mono"', size: 10 } }
                },
                tooltip: {
                    callbacks: {
                        title: (items) => {
                            if (!items || !items.length) return "";
                            const entry = entries[items[0].dataIndex];
                            if (!entry) return "";
                            const wineName = (entry.wine && entry.wine.name) || "";
                            const dishesText = Array.isArray(entry.dish_names)
                                ? entry.dish_names.join(" + ")
                                : ((entry.dish && entry.dish.name) || entry.dish_name || "");
                            const nums = Array.isArray(entry.course_numbers) ? entry.course_numbers.join("+") : (entry.course_number || (items[0].dataIndex + 1));
                            return `Pase(s) ${nums}: ${wineName}${dishesText ? " — " + dishesText : ""}`;
                        }
                    }
                }
            }
        }
    });
}

export function renderPrintableProgressionSvg(entries, isValid) {
    const container = document.getElementById("print-progression-svg-container");
    const badge = document.getElementById("print-svg-progression-badge");
    if (badge) {
        badge.textContent = isValid !== false ? "Progresión Ascendente Óptima" : "Progresión de Contraste";
    }
    if (!container || !entries || entries.length === 0) return;

    const width = 640;
    const height = 210;
    const padL = 44;
    const padR = 36;
    const padT = 18;
    const padB = 56;
    const plotW = width - padL - padR;
    const plotH = height - padT - padB;
    const count = entries.length;

    const xAt = (idx) => count === 1
        ? padL + plotW / 2
        : padL + (idx / (count - 1)) * plotW;
    const yAt = (val) => padT + plotH - ((Math.max(0, Math.min(10, val)) / 10) * plotH);

    const gridLines = [2, 4, 6, 8, 10].map(v => {
        const y = yAt(v).toFixed(1);
        return `<line x1="${padL}" y1="${y}" x2="${width - padR}" y2="${y}" stroke="rgba(35,27,22,0.1)" stroke-width="0.8" />` +
            `<text x="${padL - 8}" y="${Number(y) + 3}" text-anchor="end" font-family="'JetBrains Mono', monospace" font-size="8.5" fill="#6A5A4F">${v}</text>`;
    }).join("");

    const series = [
        { key: "body", label: "Cuerpo", color: "#6B1D28", dash: "" },
        { key: "acidity", label: "Acidez", color: "#4F5D47", dash: "" },
        { key: "tannins", label: "Taninos", color: "#231B16", dash: "4 3" },
        { key: "oak", label: "Madera", color: "#9C6F38", dash: "" }
    ];

    const pathsHtml = series.map(s => {
        const pts = entries.map((e, i) => {
            const val = (e.wine && e.wine.sensory && typeof e.wine.sensory[s.key] === "number") ? e.wine.sensory[s.key] : 5.0;
            return { x: xAt(i), y: yAt(val) };
        });
        const lineSvg = pts.length > 1
            ? `<polyline fill="none" stroke="${s.color}" stroke-width="2" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} points="${pts.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ")}" />`
            : "";
        const dotsSvg = pts.map(p => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.2" fill="${s.color}" stroke="#FAF6EE" stroke-width="1" />`).join("");
        return lineSvg + dotsSvg;
    }).join("");

    const labelsHtml = entries.map((e, i) => {
        const x = xAt(i).toFixed(1);
        const nums = Array.isArray(e.course_numbers) && e.course_numbers.length ? e.course_numbers : [(e.course_number || i + 1)];
        const stageTxt = nums.length > 1 ? `Pases ${nums.join("&")}` : `Pase ${nums[0]}`;
        const rawWine = (e.wine && e.wine.name) ? e.wine.name : "";
        const shortWine = rawWine.length > 18 ? `${rawWine.slice(0, 16)}…` : rawWine;
        return `<line x1="${x}" y1="${padT + plotH}" x2="${x}" y2="${padT + plotH + 4}" stroke="rgba(35,27,22,0.3)" stroke-width="0.8" />` +
            `<text x="${x}" y="${padT + plotH + 15}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="8.5" font-weight="600" fill="#6B1D28">${escapeHtml(stageTxt)}</text>` +
            `<text x="${x}" y="${padT + plotH + 27}" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="10.5" fill="#231B16">${escapeHtml(shortWine)}</text>`;
    }).join("");

    const legendHtml = series.map((s, idx) => {
        const lx = padL + idx * 110;
        const ly = height - 10;
        return `<line x1="${lx}" y1="${ly - 3}" x2="${lx + 14}" y2="${ly - 3}" stroke="${s.color}" stroke-width="2" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} />` +
            `<text x="${lx + 19}" y="${ly}" font-family="'JetBrains Mono', monospace" font-size="8.5" fill="#6A5A4F">${escapeHtml(s.label)}</text>`;
    }).join("");

    container.innerHTML = `
        <svg id="print-progression-svg" viewBox="0 0 ${width} ${height}" class="w-full h-auto block" role="img" aria-label="Curva vectorial de progresión sensorial de la velada" xmlns="http://www.w3.org/2000/svg">
            <rect x="0.5" y="0.5" width="${width - 1}" height="${height - 1}" rx="3" fill="#FBF8F1" stroke="rgba(35,27,22,0.14)" stroke-width="1" />
            ${gridLines}
            <line x1="${padL}" y1="${padT + plotH}" x2="${width - padR}" y2="${padT + plotH}" stroke="rgba(35,27,22,0.28)" stroke-width="1" />
            ${pathsHtml}
            ${labelsHtml}
            ${legendHtml}
        </svg>
    `;
}
