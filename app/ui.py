"""UI templates and interactive 4-tab SPA workspace for Vinum Pulse."""

_DASHBOARD_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Vinum Pulse — Atlas, Sumiller, Veladas &amp; Bodega</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Work+Sans:wght@400;500;600&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        serif: ['"Instrument Serif"', 'Georgia', 'serif'],
                        sans: ['"Work Sans"', 'system-ui', 'sans-serif'],
                        mono: ['"JetBrains Mono"', 'monospace'],
                    },
                    colors: {
                        cream: '#F7F2E8',
                        butter: '#EFE7D6',
                        espresso: '#231B16',
                        walnut: '#6A5A4F',
                        bordeaux: '#6B1D28',
                        brass: '#9C6F38',
                        sage: '#4F5D47',
                    }
                }
            }
        }
    </script>
    <style>
        :root {
            color-scheme: light;
            --ease-bistro: cubic-bezier(0.22, 1, 0.36, 1);
        }
        ::selection { background-color: #6B1D28; color: #F7F2E8; }
        body {
            background-color: #F7F2E8;
            color: #231B16;
        }
        ::-webkit-scrollbar { width: 7px; height: 7px; }
        ::-webkit-scrollbar-track { background: #EFE7D6; }
        ::-webkit-scrollbar-thumb { background: rgba(107, 29, 40, 0.25); border-radius: 4px; }

        .menu-frame {
            border-top: 1px solid rgba(35, 27, 22, 0.14);
            border-bottom: 1px solid rgba(35, 27, 22, 0.14);
        }
        .workspace-tab {
            transition: background-color 180ms var(--ease-bistro), color 180ms var(--ease-bistro), box-shadow 180ms var(--ease-bistro);
        }
        .workspace-tab.is-active {
            background-color: #6B1D28;
            color: #F7F2E8;
            box-shadow: 0 1px 4px rgba(35, 27, 22, 0.18);
        }
        .tab-panel {
            animation: panelReveal 220ms var(--ease-bistro);
        }
        @keyframes panelReveal {
            from { opacity: 0; transform: translateY(4px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .dish-row {
            transition: background-color 200ms var(--ease-bistro), padding-left 200ms var(--ease-bistro);
        }
        .dish-row:hover {
            background-color: rgba(239, 231, 214, 0.55);
        }
        .dish-row.is-active {
            background-color: #EFE7D6;
            padding-left: 0.75rem;
        }
        .style-tab, .catalog-type-pill, .catalog-view-btn, .catalog-page-btn, .atlas-layer-btn, .atlas-basemap-btn, .cellar-filter-btn {
            transition: all 180ms var(--ease-bistro);
        }
        .atlas-layer-btn.is-active, .atlas-basemap-btn.is-active, .catalog-type-pill.is-active, .catalog-view-btn.is-active, .catalog-page-btn.is-active, .cellar-filter-btn.is-active {
            background-color: #6B1D28;
            border-color: #6B1D28;
            color: #F7F2E8;
        }
        .do-pill {
            transition: all 180ms var(--ease-bistro);
            border: 1px solid rgba(35, 27, 22, 0.14);
            background-color: #EFE7D6;
            color: #6A5A4F;
        }
        .do-pill:hover {
            border-color: #6B1D28;
            color: #231B16;
        }
        .do-pill.is-active {
            background-color: #6B1D28;
            border-color: #6B1D28;
            color: #F7F2E8;
            font-weight: 500;
        }
        .occasion-btn {
            transition: all 200ms var(--ease-bistro);
        }
        .occasion-btn.is-active {
            border-color: #6B1D28;
            background-color: #EFE7D6;
            box-shadow: 0 1px 4px rgba(107, 29, 40, 0.12);
        }
        .toast-item {
            animation: toastSlideIn 220ms var(--ease-bistro);
        }
        @keyframes toastSlideIn {
            from { opacity: 0; transform: translateY(10px) scale(0.98); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        input[type="range"] {
            -webkit-appearance: none;
            appearance: none;
            background: rgba(35, 27, 22, 0.16);
            height: 2px;
        }
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 14px;
            height: 14px;
            border-radius: 999px;
            background: #6B1D28;
            border: 2px solid #F7F2E8;
            box-shadow: 0 1px 3px rgba(35, 27, 22, 0.25);
            cursor: pointer;
        }
        :focus-visible {
            outline: 2px solid #6B1D28;
            outline-offset: 2px;
        }
        .tabular-nums { font-variant-numeric: tabular-nums; }

        /* Leaflet custom styling */
        .leaflet-container {
            background: #FAF6EE !important;
            font-family: "Work Sans", sans-serif;
        }
        .vinum-editorial-tiles {
            filter: sepia(24%) saturate(52%) contrast(93%) brightness(103%);
        }
        .leaflet-control-attribution {
            background: rgba(247, 242, 232, 0.88) !important;
            color: #6A5A4F !important;
            font-family: "JetBrains Mono", monospace !important;
            font-size: 9px !important;
        }
        .leaflet-popup-content-wrapper {
            background: #FAF6EE !important;
            color: #231B16 !important;
            border: 1px solid rgba(107, 29, 40, 0.3) !important;
            border-radius: 4px !important;
            box-shadow: 0 4px 12px rgba(35, 27, 22, 0.15) !important;
            padding: 2px !important;
        }
        .leaflet-popup-tip {
            background: #FAF6EE !important;
        }
        .custom-pin {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 22px;
            height: 22px;
            border-radius: 50%;
            background: #6B1D28;
            border: 2px solid #FAF6EE;
            box-shadow: 0 2px 6px rgba(35, 27, 22, 0.35);
            cursor: pointer;
            transition: transform 150ms ease;
        }
        .custom-pin:hover {
            transform: scale(1.22);
            background: #9C6F38;
        }
        .custom-pin-inner {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #F7F2E8;
        }
        .custom-region-pin {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: rgba(156, 111, 56, 0.92);
            border: 2px solid #231B16;
            box-shadow: 0 2px 8px rgba(35, 27, 22, 0.3);
            cursor: pointer;
            transition: transform 150ms ease;
        }
        .custom-region-pin:hover {
            transform: scale(1.18);
            background: #6B1D28;
        }
        .custom-region-pin-inner {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #FAF6EE;
        }

        /* Print Media Styles for Printable Menu Card */
        @page {
            size: A4 portrait;
            margin: 14mm 16mm;
        }
        #printable-menu-card.print-fit-one-page {
            max-width: 700px;
            margin-inline: auto;
            padding: 1.25rem 1.75rem;
            gap: 0;
        }
        #printable-menu-card.print-fit-one-page > * + * {
            margin-top: 0.85rem;
        }
        #printable-menu-card.print-fit-one-page .print-card-header {
            padding-bottom: 0.65rem;
        }
        #printable-menu-card.print-fit-one-page #print-card-title {
            font-size: 1.8rem;
            line-height: 1.15;
        }
        #printable-menu-card.print-fit-one-page #print-card-subtitle {
            font-size: 0.8rem;
        }
        #printable-menu-card.print-fit-one-page #print-courses-list > * + * {
            margin-top: 0.55rem;
        }
        #printable-menu-card.print-fit-one-page .print-course-block {
            padding-top: 0.55rem;
        }
        #printable-menu-card.print-fit-one-page .print-course-block:first-child {
            padding-top: 0;
        }
        #printable-menu-card.print-fit-one-page .print-course-block > * + * {
            margin-top: 0.25rem;
        }
        #printable-menu-card.print-fit-one-page .print-course-block h4 {
            font-size: 1.12rem;
            line-height: 1.2;
        }
        #printable-menu-card.print-fit-one-page .print-course-wine-name {
            font-size: 1.02rem;
            line-height: 1.2;
        }
        #printable-menu-card.print-fit-one-page .print-course-note {
            font-size: 0.76rem;
            line-height: 1.28;
        }
        #printable-menu-card.print-fit-one-page #print-progression-curve-section {
            padding-top: 0.65rem;
        }
        #printable-menu-card.print-fit-one-page #print-progression-svg {
            max-height: 132px;
            width: auto;
            margin: 0 auto;
        }
        #printable-menu-card.print-fit-one-page .print-card-footer {
            padding-top: 0.55rem;
        }
        #printable-menu-card.print-hide-curve #print-progression-curve-section {
            display: none !important;
        }
        @media print {
            html, body {
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                background-color: #FFFFFF !important;
                color: #231B16 !important;
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }
            main {
                display: block !important;
                max-width: 100% !important;
                width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }
            .no-print, .print-hide-price, [data-price], #plan-total-price,
            #app-header, header, footer, #toast-container, #error-banner,
            #add-wine-modal, #print-controls-bar,
            #panel-atlas, #panel-carte, #panel-bodega,
            #occasion-selector, #plan-inputs-container, #btn-generate-menu-plan,
            #btn-print-menu, #progression-chart-panel,
            #menu-plan-results > div:not(#printable-menu-stage) {
                display: none !important;
            }
            #panel-veladas, #evening-planner-section, #menu-plan-results {
                display: block !important;
                border: none !important;
                padding: 0 !important;
                margin: 0 !important;
            }
            #printable-menu-stage {
                display: block !important;
                width: 100% !important;
                max-width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }
            #printable-menu-card {
                display: block !important;
                box-sizing: border-box !important;
                width: 100% !important;
                max-width: 100% !important;
                margin: 0 !important;
                background-color: #FAF6EE !important;
                border: 1.5px solid #231B16 !important;
                box-shadow: none !important;
                padding: 1.5rem 1.85rem !important;
                break-inside: auto !important;
                page-break-inside: auto !important;
            }
            body.print-fit-one-page-mode #printable-menu-stage {
                overflow: visible !important;
                break-inside: avoid !important;
                page-break-inside: avoid !important;
            }
            body.print-fit-one-page-mode #printable-menu-card {
                padding: 1.15rem 1.5rem !important;
                zoom: var(--print-fit-scale, 1) !important;
                break-inside: avoid !important;
                page-break-inside: avoid !important;
            }
            .print-card-header, .print-course-heading,
            #printable-menu-card h3, #printable-menu-card h4 {
                break-after: avoid !important;
                page-break-after: avoid !important;
            }
            .print-course-block, .print-group-block, #print-progression-curve-section {
                break-inside: avoid !important;
                page-break-inside: avoid !important;
            }
        }
    </style>
    <style id="dynamic-print-page-style"></style>
</head>
<body class="min-h-screen font-sans antialiased text-espresso flex flex-col">
    <!-- Sticky Editorial App-Shell Header -->
    <header id="app-header" class="sticky top-0 z-40 bg-cream/95 backdrop-blur-md border-b border-espresso/15 no-print">
        <div class="max-w-6xl mx-auto px-4 sm:px-8 py-3 space-y-3">
            <!-- Brand Identity & Global KPI Pills -->
            <div class="flex flex-wrap items-center justify-between gap-3">
                <a href="#atlas" onclick="switchTab('atlas'); return false;" class="flex items-center gap-3 group focus:outline-none">
                    <span class="w-9 h-9 rounded-full bg-bordeaux text-cream flex items-center justify-center shadow-xs group-hover:bg-espresso transition">
                        <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                            <path d="M8 22h8M12 15v7M6 3h12l-1.2 6.5a5 5 0 0 1-9.6 0L6 3Z"/>
                        </svg>
                    </span>
                    <div>
                        <div class="flex items-baseline gap-2.5">
                            <h1 class="font-serif text-2xl sm:text-3xl tracking-tight text-espresso leading-none">Vinum Pulse</h1>
                            <span class="hidden sm:inline text-xs font-serif italic text-walnut">Cave &amp; Table</span>
                        </div>
                        <p class="text-[11px] font-mono text-walnut/85 hidden md:block">
                            Atlas Cartográfico, Sumiller Sensorial, Veladas &amp; Bodega Personal
                        </p>
                    </div>
                </a>

                <!-- Global KPI Pills -->
                <div id="global-kpis" class="flex flex-wrap items-center gap-2 text-[11px] font-mono">
                    <span id="kpi-wines-count" class="px-2.5 py-1 rounded bg-butter border border-espresso/12 text-espresso tabular-nums">
                        __KPI_WINES_COUNT__ Vinos
                    </span>
                    <span id="kpi-regions-count" class="px-2.5 py-1 rounded bg-butter border border-espresso/12 text-bordeaux tabular-nums">
                        __KPI_REGIONS_COUNT__ D.O.
                    </span>
                    <button type="button" id="kpi-cellar-pill" onclick="switchTab('bodega')" class="px-2.5 py-1 rounded bg-cream hover:bg-butter border border-bordeaux/25 text-espresso transition cursor-pointer tabular-nums flex items-center gap-1.5">
                        <span class="w-1.5 h-1.5 rounded-full bg-sage"></span>
                        <span>Bodega: <strong id="kpi-cellar-bottles">0</strong> bot. · <strong id="kpi-cellar-value">0 €</strong></span>
                    </button>
                </div>
            </div>

            <!-- 4-Tab Segmented Workspace Navigation Bar -->
            <nav id="workspace-tablist" role="tablist" aria-label="Espacios de trabajo de Vinum Pulse" class="flex items-center gap-1.5 p-1 rounded bg-butter/85 border border-espresso/12 overflow-x-auto">
                <button type="button" role="tab" id="tab-btn-atlas" data-tab="atlas" aria-controls="panel-atlas" aria-selected="true" tabindex="0" class="workspace-tab is-active flex-1 min-w-[140px] py-2 px-3.5 rounded-sm text-xs font-mono uppercase tracking-wider flex items-center justify-center gap-2 cursor-pointer whitespace-nowrap">
                    <span aria-hidden="true">🗺️</span>
                    <span>Atlas &amp; Terroir</span>
                </button>
                <button type="button" role="tab" id="tab-btn-carte" data-tab="carte" aria-controls="panel-carte" aria-selected="false" tabindex="-1" class="workspace-tab text-walnut hover:text-espresso flex-1 min-w-[160px] py-2 px-3.5 rounded-sm text-xs font-mono uppercase tracking-wider flex items-center justify-center gap-2 cursor-pointer whitespace-nowrap">
                    <span aria-hidden="true">🍷</span>
                    <span>La Carte &amp; Sommelier</span>
                </button>
                <button type="button" role="tab" id="tab-btn-veladas" data-tab="veladas" aria-controls="panel-veladas" aria-selected="false" tabindex="-1" class="workspace-tab text-walnut hover:text-espresso flex-1 min-w-[160px] py-2 px-3.5 rounded-sm text-xs font-mono uppercase tracking-wider flex items-center justify-center gap-2 cursor-pointer whitespace-nowrap">
                    <span aria-hidden="true">🕯️</span>
                    <span>Diseñador de Veladas</span>
                </button>
                <button type="button" role="tab" id="tab-btn-bodega" data-tab="bodega" aria-controls="panel-bodega" aria-selected="false" tabindex="-1" class="workspace-tab text-walnut hover:text-espresso flex-1 min-w-[140px] py-2 px-3.5 rounded-sm text-xs font-mono uppercase tracking-wider flex items-center justify-center gap-2 cursor-pointer whitespace-nowrap">
                    <span aria-hidden="true">🍾</span>
                    <span>Mi Bodega</span>
                    <span id="tab-badge-bodega" class="px-1.5 py-0.5 text-[10px] rounded-full bg-cream/85 text-bordeaux font-semibold tabular-nums">0</span>
                </button>
            </nav>
        </div>
    </header>

    <main class="max-w-6xl w-full mx-auto px-4 sm:px-8 py-6 sm:py-8 flex-1 space-y-6">
        <!-- Inline Error Banner -->
        <div id="error-banner" role="alert" class="hidden border border-bordeaux/30 bg-butter px-4 py-3 rounded text-bordeaux text-sm flex items-center justify-between gap-4 no-print">
            <span id="error-message">No hay vinos disponibles con estos filtros.</span>
            <button type="button" onclick="hideError()" class="text-xs font-mono underline underline-offset-4 cursor-pointer">Cerrar</button>
        </div>

        <!-- ================================================================== -->
        <!-- TAB 1: ATLAS & TERROIR (#atlas)                                    -->
        <!-- ================================================================== -->
        <section id="panel-atlas" role="tabpanel" aria-labelledby="tab-btn-atlas" class="tab-panel space-y-8 no-print">
            <div id="atlas-section" class="space-y-6">
                <!-- Section Title & Layer Toggles -->
                <div class="flex flex-wrap items-end justify-between gap-4 border-b border-espresso/15 pb-4">
                    <div class="space-y-1">
                        <div class="text-xs font-mono text-bordeaux uppercase tracking-wider flex items-center gap-2">
                            <span class="inline-block w-2 h-2 rounded-full bg-bordeaux"></span>
                            Geografía &amp; Terroir Europeo
                        </div>
                        <h2 class="font-serif text-3xl sm:text-4xl text-espresso tracking-tight">
                            Atlas Cartográfico de Terroirs &amp; Bodegas D.O.
                        </h2>
                        <p class="font-serif italic text-base text-walnut">
                            __KPI_REGIONS_COUNT__ Denominaciones de Origen y __KPI_WINES_COUNT__ bodegas emblemáticas en __KPI_COUNTRIES_COUNT__ países
                        </p>
                    </div>

                    <div class="flex flex-wrap items-center gap-2">
                        <!-- Layer Toggles (wineries / regions / all) -->
                        <div id="atlas-layer-bar" role="group" aria-label="Capas del mapa" class="inline-flex rounded border border-espresso/15 bg-butter/60 p-0.5 text-[11px] font-mono">
                            <button type="button" data-layer="wineries" class="atlas-layer-btn is-active px-2.5 py-1 rounded-xs cursor-pointer">Bodegas</button>
                            <button type="button" data-layer="regions" class="atlas-layer-btn px-2.5 py-1 rounded-xs text-walnut hover:text-espresso cursor-pointer">Regiones D.O.</button>
                            <button type="button" data-layer="all" class="atlas-layer-btn px-2.5 py-1 rounded-xs text-walnut hover:text-espresso cursor-pointer">Todo</button>
                        </div>
                        <span id="atlas-status-badge" class="px-3 py-1.5 text-xs font-mono rounded bg-butter text-bordeaux border border-bordeaux/20 tabular-nums">
                            __KPI_REGIONS_COUNT__ Regiones · __KPI_WINES_COUNT__ Bodegas
                        </span>
                    </div>
                </div>

                <!-- Country Quick-Select Pill Bar (European Atlas) -->
                <div class="space-y-2">
                    <div class="flex justify-between items-center text-xs font-mono text-walnut">
                        <span>Atlas Vitivinícola Europeo · Selección de País</span>
                        <span id="atlas-selected-country-label" class="text-bordeaux font-medium">Europa (__KPI_COUNTRIES_COUNT__ Países)</span>
                    </div>
                    <div id="country-pills-bar" role="group" aria-label="Filtro de país del atlas" class="flex flex-wrap gap-2 text-xs font-mono">
                        <button type="button" data-country="" class="country-pill do-pill px-3 py-1.5 rounded-sm is-active cursor-pointer">Todos (Europa)</button>
                        <button type="button" data-country="España" class="country-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">España</button>
                        <button type="button" data-country="Francia" class="country-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Francia</button>
                        <button type="button" data-country="Italia" class="country-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Italia</button>
                        <button type="button" data-country="Inglaterra" class="country-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Inglaterra</button>
                    </div>
                </div>

                <!-- Wine Type Quick-Select Pill Bar -->
                <div class="space-y-2">
                    <div class="flex justify-between items-center text-xs font-mono text-walnut">
                        <span>Filtro por Tipo de Vino</span>
                        <span id="atlas-selected-type-label" class="text-bordeaux font-medium">Todos los tipos</span>
                    </div>
                    <div id="atlas-wine-type-pills-bar" role="group" aria-label="Filtro de tipo de vino del atlas" class="flex flex-wrap gap-2 text-xs font-mono">
                        <button type="button" data-wine-type="" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm is-active cursor-pointer">Todos</button>
                        <button type="button" data-wine-type="Red" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Tinto</button>
                        <button type="button" data-wine-type="White" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Blanco</button>
                        <button type="button" data-wine-type="Sparkling" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Espumoso</button>
                        <button type="button" data-wine-type="Rose" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Rosado</button>
                        <button type="button" data-wine-type="Fortified" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Generoso</button>
                        <button type="button" data-wine-type="Vermouth" class="atlas-type-pill do-pill px-3 py-1.5 rounded-sm cursor-pointer">Vermut</button>
                    </div>
                </div>

                <!-- D.O. Quick-Select Pill Bar -->
                <div class="space-y-2">
                    <div class="flex justify-between items-center text-xs font-mono text-walnut">
                        <span>Filtro por Denominación / AOC / DOCG / PDO</span>
                        <span id="atlas-selected-do-label" class="text-bordeaux font-medium">Todas las regiones</span>
                    </div>
                    <div id="do-pills-bar" class="flex flex-wrap gap-2 text-xs font-mono">
                        <button type="button" data-do="" class="do-pill px-3 py-1.5 rounded-sm is-active cursor-pointer">Todas (32 Regiones)</button>
                    </div>
                </div>

                <!-- Asymmetric Map (7 cols) & Terroir Inspector (5 cols) -->
                <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                    <!-- Map Column -->
                    <div class="lg:col-span-7 space-y-3">
                        <div class="relative w-full h-[460px] rounded border border-espresso/15 overflow-hidden bg-[#FAF6EE] shadow-xs">
                            <div id="atlas-map" class="w-full h-full z-10"></div>
                            <!-- Deterministic SVG Fallback -->
                            <div id="atlas-svg-fallback" class="hidden absolute inset-0 w-full h-full bg-[#FAF6EE] p-4 flex-col justify-between gap-2 z-20 overflow-hidden">
                                <div class="flex justify-between items-center text-xs font-mono text-walnut border-b border-espresso/10 pb-2 shrink-0">
                                    <span class="flex items-center gap-1.5">
                                        <span class="w-2 h-2 rounded-full bg-sage"></span>
                                        Atlas Vectorial Europeo (SVG Offline)
                                    </span>
                                    <span id="svg-fallback-counter" class="text-bordeaux font-medium tabular-nums">__KPI_REGIONS_COUNT__ Regiones · __KPI_WINES_COUNT__ Bodegas</span>
                                </div>
                                <div id="svg-map-canvas" class="w-full flex-1 min-h-0 flex items-center justify-center"></div>
                            </div>
                        </div>
                        <div class="flex flex-wrap justify-between items-center text-[11px] font-mono text-walnut px-1 gap-2">
                            <div id="atlas-basemap-bar" role="group" aria-label="Proveedor cartográfico" class="inline-flex rounded border border-espresso/15 bg-butter/60 p-0.5 text-[10px] font-mono">
                                <button type="button" data-basemap="osm-editorial" title="OpenStreetMap Editorial (Zero-Key Open Source)" aria-label="OpenStreetMap Editorial (Zero-Key Open Source)" class="atlas-basemap-btn is-active px-2 py-0.5 rounded-xs cursor-pointer">OSM Editorial</button>
                                <button type="button" data-basemap="ign-espana" title="IGN España (CC-BY 4.0 Open Source)" aria-label="IGN España (CC-BY 4.0 Open Source)" class="atlas-basemap-btn px-2 py-0.5 rounded-xs text-walnut hover:text-espresso cursor-pointer">IGN España</button>
                                <button type="button" data-basemap="svg-offline" title="Atlas Vectorial SVG Offline" aria-label="Atlas Vectorial SVG Offline" class="atlas-basemap-btn px-2 py-0.5 rounded-xs text-walnut hover:text-espresso cursor-pointer">SVG Offline</button>
                            </div>
                        </div>
                        <p class="text-[11px] font-mono text-walnut/80 px-1">
                            Haz clic en un marcador para inspeccionar el terroir y actualizar el Radar Sensorial 5D.
                        </p>
                    </div>

                    <!-- Terroir & Climate Inspector -->
                    <aside id="terroir-card" class="lg:col-span-5 bg-butter/60 border border-espresso/12 rounded p-6 space-y-5">
                        <div class="border-b border-espresso/15 pb-4 space-y-1.5">
                            <div class="flex justify-between items-baseline">
                                <span id="terroir-community" class="text-xs font-mono text-bordeaux uppercase tracking-wider">La Rioja</span>
                                <span id="terroir-altitude" class="text-xs font-mono text-walnut tabular-nums">580 m altitud</span>
                            </div>
                            <h3 id="terroir-do-name" class="font-serif text-2xl sm:text-3xl text-espresso leading-tight">D.O.Ca. Rioja</h3>
                            <p id="terroir-tagline" class="text-xs text-walnut leading-relaxed italic">
                                Cuna histórica del roble y la elegancia clásica de guarda española.
                            </p>
                        </div>

                        <dl class="space-y-2.5 text-xs">
                            <div class="flex justify-between items-baseline border-b border-espresso/8 pb-1.5">
                                <dt class="font-mono text-walnut">Clima</dt>
                                <dd id="terroir-climate" class="font-medium text-espresso text-right max-w-[65%]">Continental templado</dd>
                            </div>
                            <div class="flex justify-between items-baseline border-b border-espresso/8 pb-1.5">
                                <dt class="font-mono text-walnut">Suelo</dt>
                                <dd id="terroir-soil" class="font-medium text-espresso text-right max-w-[65%]">Arcilloso-calcáreo</dd>
                            </div>
                            <div class="flex justify-between items-baseline border-b border-espresso/8 pb-1.5">
                                <dt class="font-mono text-walnut">Uva Emblema</dt>
                                <dd id="terroir-grape" class="font-medium text-bordeaux text-right max-w-[65%]">Tempranillo, Garnacha</dd>
                            </div>
                            <div class="flex justify-between items-baseline border-b border-espresso/8 pb-1.5">
                                <dt class="font-mono text-walnut">Bodega Activa</dt>
                                <dd id="terroir-winery" class="font-medium text-espresso text-right max-w-[65%]">La Rioja Alta, S.A.</dd>
                            </div>
                            <div class="flex justify-between items-baseline border-b border-espresso/8 pb-1.5">
                                <dt class="font-mono text-walnut">Vino Destacado</dt>
                                <dd id="terroir-wine-name" class="font-serif text-sm text-espresso text-right max-w-[65%]">Viña Ardanza Reserva</dd>
                            </div>
                        </dl>

                        <div class="space-y-2 pt-1">
                            <div class="flex justify-between items-baseline">
                                <h4 class="font-serif italic text-sm text-walnut">Bodegas en esta D.O.</h4>
                                <span id="terroir-winery-count" class="text-[11px] font-mono text-walnut">3 bodegas</span>
                            </div>
                            <div id="terroir-wineries-list" class="space-y-1.5 max-h-[140px] overflow-y-auto pr-1"></div>
                        </div>

                        <!-- Contextual Bridges from Atlas -->
                        <div class="pt-2 border-t border-espresso/12 space-y-2.5">
                            <button type="button" id="btn-sync-radar" class="w-full py-2.5 px-4 bg-bordeaux text-cream text-xs font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition shadow-xs cursor-pointer">
                                Proyectar Perfil en Radar 5D
                            </button>
                            <div class="grid grid-cols-2 gap-2.5">
                                <button type="button" id="btn-atlas-to-carte" class="py-2 px-3 bg-cream hover:bg-butter text-espresso border border-espresso/20 text-xs font-mono rounded transition cursor-pointer flex items-center justify-center gap-1">
                                    <span>Ver en La Carte →</span>
                                </button>
                                <button type="button" id="btn-atlas-to-bodega" class="py-2 px-3 bg-cream hover:bg-butter text-bordeaux border border-bordeaux/30 text-xs font-mono rounded transition cursor-pointer flex items-center justify-center gap-1 font-medium">
                                    <span>+ Bodega</span>
                                </button>
                            </div>
                        </div>
                    </aside>
                </div>

                <!-- 5-Axis Sensory Radar Comparison Panel (Integrated in Tab 1) -->
                <div id="atlas-radar-panel" class="bg-butter/45 border border-espresso/15 rounded p-6 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
                    <div class="lg:col-span-5 space-y-3">
                        <div class="flex items-center justify-between gap-2">
                            <span class="text-xs font-mono text-bordeaux uppercase tracking-wider">Radar Sensorial 5D · Comparativa Terroir</span>
                            <span id="atlas-radar-score" class="px-2.5 py-0.5 text-xs font-mono rounded bg-sage/15 text-sage border border-sage/30 tabular-nums font-medium">
                                92.0% afinidad
                            </span>
                        </div>
                        <h3 id="atlas-radar-title" class="font-serif text-2xl sm:text-3xl text-espresso leading-tight">
                            Viña Ardanza Reserva
                        </h3>
                        <p id="atlas-radar-subtitle" class="text-xs font-mono text-walnut">
                            La Rioja Alta, S.A. · D.O.Ca. Rioja · 34.00 €
                        </p>
                        <p id="atlas-radar-notes" class="font-serif italic text-sm text-walnut leading-relaxed">
                            Selecciona una bodega o región en el mapa para comparar su huella de Cuerpo, Acidez, Taninos, Fruta y Madera frente al plato de referencia.
                        </p>

                        <!-- Reference Dish selector for live radar overlay -->
                        <div class="pt-2 space-y-1.5">
                            <label for="atlas-radar-dish-select" class="block text-[11px] font-mono text-walnut uppercase tracking-wide">
                                Comparar contra plato de La Carte
                            </label>
                            <select id="atlas-radar-dish-select" class="w-full bg-cream border border-espresso/20 rounded p-2 text-xs font-sans text-espresso focus:border-bordeaux focus:ring-0">
                            </select>
                        </div>

                        <!-- 5-Axis Numeric Strip -->
                        <div id="atlas-sensory-bars" class="grid grid-cols-5 gap-2 pt-2 text-center font-mono">
                            <div class="bg-cream border border-espresso/10 rounded py-1.5 px-1">
                                <div class="text-[10px] text-walnut">Cuerpo</div>
                                <div id="atlas-val-body" class="text-xs font-semibold text-espresso tabular-nums">7.5</div>
                            </div>
                            <div class="bg-cream border border-espresso/10 rounded py-1.5 px-1">
                                <div class="text-[10px] text-walnut">Acidez</div>
                                <div id="atlas-val-acidity" class="text-xs font-semibold text-espresso tabular-nums">7.0</div>
                            </div>
                            <div class="bg-cream border border-espresso/10 rounded py-1.5 px-1">
                                <div class="text-[10px] text-walnut">Taninos</div>
                                <div id="atlas-val-tannins" class="text-xs font-semibold text-espresso tabular-nums">7.5</div>
                            </div>
                            <div class="bg-cream border border-espresso/10 rounded py-1.5 px-1">
                                <div class="text-[10px] text-walnut">Fruta</div>
                                <div id="atlas-val-fruit" class="text-xs font-semibold text-espresso tabular-nums">7.5</div>
                            </div>
                            <div class="bg-cream border border-espresso/10 rounded py-1.5 px-1">
                                <div class="text-[10px] text-walnut">Madera</div>
                                <div id="atlas-val-oak" class="text-xs font-semibold text-espresso tabular-nums">8.0</div>
                            </div>
                        </div>
                    </div>

                    <div class="lg:col-span-7 flex flex-col items-center justify-center space-y-2">
                        <div class="relative w-full max-w-[300px] aspect-square">
                            <canvas id="atlasRadarChart"></canvas>
                        </div>
                        <div class="flex justify-center gap-5 text-[11px] font-mono text-walnut">
                            <span class="flex items-center gap-1.5">
                                <span class="w-2.5 h-2.5 rounded-full bg-bordeaux"></span> Terroir / Vino Activo
                            </span>
                            <span class="flex items-center gap-1.5">
                                <span class="w-2.5 h-2.5 rounded-full bg-brass"></span> Demanda del Plato
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- ================================================================== -->
        <!-- TAB 2: LA CARTE & SOMMELIER (#carte)                               -->
        <!-- ================================================================== -->
        <section id="panel-carte" role="tabpanel" aria-labelledby="tab-btn-carte" class="tab-panel hidden space-y-12 no-print">
            <!-- Instant Dish-to-Wine Pairing Workbench -->
            <div class="menu-frame py-8 grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-start">
                <!-- Left: La Carte & Cellar Preferences (5 cols) -->
                <aside class="lg:col-span-5 space-y-8">
                    <!-- La Carte Collapsible Section -->
                    <section class="space-y-4">
                        <div class="flex justify-between items-baseline border-b border-espresso/15 pb-2.5">
                            <h2 class="font-serif text-2xl text-espresso">La Carte</h2>
                            <span id="dish-counter" class="text-xs font-serif italic text-walnut">Cargando carta...</span>
                        </div>

                        <!-- Active Dish Summary Chip -->
                        <div id="active-dish-chip" class="bg-butter/70 border border-espresso/12 rounded p-3.5 space-y-2 transition-all">
                            <div class="flex items-center justify-between gap-2">
                                <div class="flex items-center gap-2">
                                    <span class="inline-block w-2 h-2 rounded-full bg-bordeaux"></span>
                                    <span class="text-[10px] font-mono uppercase tracking-wider text-bordeaux font-semibold">Plato seleccionado</span>
                                    <span id="active-dish-category" class="text-[10px] font-mono px-2 py-0.5 rounded bg-cream border border-espresso/10 text-walnut">Carnes y Caza</span>
                                </div>
                                <button type="button" id="btn-expand-carte" class="text-xs font-mono text-bordeaux hover:underline flex items-center gap-1 cursor-pointer">
                                    <span>Cambiar plato</span> <span id="btn-expand-carte-chevron">▾</span>
                                </button>
                            </div>
                            <div class="flex items-baseline justify-between gap-3">
                                <h3 id="active-dish-name" class="font-serif text-lg text-bordeaux font-medium">Chuletón de vaca vieja a la brasa</h3>
                            </div>
                            <p id="active-dish-desc" class="text-xs text-walnut/90 line-clamp-1 italic">Corte de lomo alto madurado 45 días asado con leña de encina.</p>
                        </div>

                        <!-- Accordion container for dishes (#dish-grid) -->
                        <div id="dish-grid" class="space-y-2"></div>
                    </section>

                    <!-- En Bodega: Budget and Style Filters -->
                    <section class="space-y-6 pt-2">
                        <h2 class="font-serif text-2xl text-espresso border-b border-espresso/15 pb-2.5">Preferencias de Maridaje</h2>

                        <div class="space-y-3">
                            <div class="flex justify-between items-baseline">
                                <label for="budget-slider" class="text-sm text-walnut">Presupuesto por botella</label>
                                <span id="budget-value" class="font-mono text-base text-bordeaux tabular-nums">50 €</span>
                            </div>
                            <input id="budget-slider" type="range" min="15" max="80" step="5" value="50" class="w-full cursor-pointer">
                            <div class="flex justify-between text-[11px] font-mono text-walnut/80">
                                <span>15 €</span>
                                <span>45 €</span>
                                <span>80 €</span>
                            </div>
                        </div>

                        <div class="space-y-2.5">
                            <span class="block text-sm text-walnut">Estilo</span>
                            <div class="flex flex-wrap gap-x-5 gap-y-2 border-b border-espresso/10 pb-1" id="type-selector">
                                <button type="button" data-type="" class="style-tab pb-1.5 text-sm font-medium border-b-2 border-bordeaux text-bordeaux cursor-pointer">Todos</button>
                                <button type="button" data-type="Red" class="style-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Tinto</button>
                                <button type="button" data-type="White" class="style-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Blanco</button>
                                <button type="button" data-type="Sparkling" class="style-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Espumoso</button>
                                <button type="button" data-type="Fortified" class="style-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Generoso</button>
                                <button type="button" data-type="Vermouth" class="style-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Vermut</button>
                            </div>
                        </div>

                        <div class="space-y-2.5">
                            <span class="block text-sm text-walnut">País de Origen</span>
                            <div class="flex flex-wrap gap-x-5 gap-y-2 border-b border-espresso/10 pb-1" id="country-selector" role="group" aria-label="País preferido de maridaje">
                                <button type="button" data-country="" class="pairing-country-tab pb-1.5 text-sm font-medium border-b-2 border-bordeaux text-bordeaux cursor-pointer">Todos</button>
                                <button type="button" data-country="España" class="pairing-country-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">España</button>
                                <button type="button" data-country="Francia" class="pairing-country-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Francia</button>
                                <button type="button" data-country="Italia" class="pairing-country-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Italia</button>
                                <button type="button" data-country="Inglaterra" class="pairing-country-tab pb-1.5 text-sm border-b-2 border-transparent text-walnut hover:text-espresso cursor-pointer">Inglaterra</button>
                            </div>
                        </div>
                    </section>
                </aside>

                <!-- Right: Le Choix du Sommelier (7 cols) -->
                <section id="results-section" class="lg:col-span-7 lg:border-l lg:border-espresso/12 lg:pl-10 space-y-6">
                    <div id="res-fallback-note" class="hidden px-3.5 py-2 rounded bg-butter/80 border border-brass/35 text-xs font-mono text-walnut"></div>
                    <div id="res-recipe-link-wrap" class="hidden flex items-center justify-between gap-2 px-3.5 py-2 rounded bg-butter/60 border border-espresso/12 text-xs font-mono">
                        <span class="text-walnut">Receta vinculada en Mise en Place MD</span>
                        <a id="res-recipe-link" href="#" target="_blank" rel="noopener noreferrer" class="text-bordeaux hover:underline font-medium">Abrir receta paso a paso →</a>
                    </div>
                    <!-- Wine Header -->
                    <div class="flex flex-wrap justify-between items-baseline gap-4 border-b border-espresso/15 pb-5">
                        <div class="space-y-1">
                            <div class="text-xs font-mono text-walnut flex items-center gap-2">
                                <span id="res-appellation" class="text-bordeaux uppercase tracking-wider">D.O.Ca. Rioja</span>
                                <span aria-hidden="true">·</span>
                                <span id="res-vintage" class="tabular-nums">Añada 2017</span>
                            </div>
                            <h3 id="res-name" class="font-serif text-3xl sm:text-4xl text-espresso leading-tight">Viña Ardanza Reserva</h3>
                            <p id="res-winery" class="font-serif italic text-lg text-walnut">La Rioja Alta, S.A.</p>
                        </div>
                        <div class="text-right space-y-1">
                            <div id="res-price" class="font-mono text-2xl text-espresso tabular-nums">34.00 €</div>
                            <div class="text-xs font-mono text-sage tabular-nums">
                                <span id="res-score">96.5%</span> afinidad
                            </div>
                        </div>
                    </div>

                    <!-- Contextual Bridge Action Bar on Pairing Recommendation -->
                    <div class="flex flex-wrap items-center justify-between gap-3 bg-butter/55 border border-espresso/12 rounded px-4 py-2.5">
                        <div class="flex flex-wrap items-center gap-x-6 gap-y-1 text-xs text-walnut">
                            <span>Servicio <strong id="res-temp" class="font-medium text-espresso tabular-nums">17 °C</strong></span>
                            <span>Decantación <strong id="res-decant" class="font-medium text-espresso tabular-nums">30 min</strong></span>
                            <span>Copa <strong id="res-glass" class="font-medium text-espresso">Burdeos</strong></span>
                        </div>
                        <div class="flex flex-wrap items-center gap-2">
                            <button type="button" id="btn-pairing-add-cellar" class="px-3 py-1.5 bg-bordeaux text-cream text-[11px] font-mono rounded hover:bg-bordeaux/90 transition cursor-pointer">
                                + Añadir a Bodega
                            </button>
                            <button type="button" id="btn-pairing-plan-velada" class="px-3 py-1.5 bg-cream hover:bg-butter text-espresso border border-espresso/20 text-[11px] font-mono rounded transition cursor-pointer">
                                Planificar Velada →
                            </button>
                            <button type="button" id="btn-pairing-view-atlas" class="px-2.5 py-1.5 bg-transparent hover:bg-butter text-walnut hover:text-espresso border border-espresso/15 text-[11px] font-mono rounded transition cursor-pointer">
                                Ver en Atlas
                            </button>
                        </div>
                    </div>

                    <!-- Editorial Bottle Visual, Wine Hook & Radar (3-part responsive grid) -->
                    <div class="grid grid-cols-1 sm:grid-cols-12 gap-6 items-center">
                        <!-- Col 1: Editorial Bottle & Label Visual -->
                        <div class="sm:col-span-3 flex flex-col items-center justify-center">
                            <div id="res-bottle-visual" class="relative w-full max-w-[130px] flex flex-col items-center">
                                <img id="res-bottle-img" src="" alt="Botella de vino" class="hidden max-h-[220px] object-contain drop-shadow">
                                <div id="res-bottle-svg-container" class="w-full flex justify-center"></div>
                                <span id="res-bottle-badge" class="mt-2 text-[10px] font-mono px-2 py-0.5 rounded bg-butter border border-espresso/15 text-bordeaux font-medium text-center">
                                    Botella Bordelesa
                                </span>
                            </div>
                        </div>

                        <!-- Col 2: Wine Hook, Explanation & Tasting Notes Expansion -->
                        <div class="sm:col-span-5 space-y-4">
                            <p id="res-tagline" class="font-serif italic text-xl text-bordeaux leading-snug">
                                Elegancia clásica riojana de taninos sedosos y crianza pausada en roble americano.
                            </p>
                            <p id="res-explanation" class="text-xs sm:text-sm text-espresso/90 leading-relaxed">
                                Cargando análisis sensorial...
                            </p>
                            <div class="pt-1">
                                <button type="button" id="btn-toggle-tasting-notes" aria-expanded="false" class="group inline-flex items-center gap-1.5 text-xs font-mono text-walnut hover:text-bordeaux py-1.5 px-3 rounded bg-butter/60 hover:bg-butter border border-espresso/10 transition cursor-pointer">
                                    <span id="btn-toggle-tasting-notes-label">Ver notas de cata completas del sumiller</span>
                                    <span id="btn-toggle-tasting-notes-icon" class="text-bordeaux transition-transform duration-200">▾</span>
                                </button>
                                <blockquote id="res-notes-panel" class="hidden mt-2.5 border-l-2 border-bordeaux pl-3 py-1.5 bg-butter/30 rounded-r transition-all duration-300">
                                    <p id="res-notes" class="font-serif italic text-sm sm:text-base text-walnut leading-relaxed">
                                        Cargando descriptores...
                                    </p>
                                </blockquote>
                            </div>
                        </div>

                        <!-- Col 3: 5D Radar Chart -->
                        <div class="sm:col-span-4 space-y-2">
                            <div class="relative w-full aspect-square max-w-[220px] mx-auto">
                                <canvas id="radarChart"></canvas>
                            </div>
                            <div class="flex justify-center gap-4 text-[10px] font-mono text-walnut">
                                <span class="flex items-center gap-1">
                                    <span class="w-2 h-2 rounded-full bg-bordeaux"></span> Vino
                                </span>
                                <span class="flex items-center gap-1">
                                    <span class="w-2 h-2 rounded-full bg-brass"></span> Plato
                                </span>
                            </div>
                        </div>
                    </div>

                    <!-- Cellar Alternatives -->
                    <div class="space-y-3 pt-4 border-t border-espresso/12">
                        <h4 class="font-serif italic text-lg text-walnut">Otras botellas recomendadas</h4>
                        <div id="res-alternatives" class="divide-y divide-espresso/10"></div>
                    </div>
                </section>
            </div>

            <!-- Full Searchable, Paginated & Groupable European Wine Catalog -->
            <section id="catalog-section" class="space-y-5">
                <div class="flex flex-wrap items-end justify-between gap-4 border-b border-espresso/15 pb-4">
                    <div class="space-y-1">
                        <div class="text-xs font-mono text-bordeaux uppercase tracking-wider">Catálogo Completo · __KPI_REGIONS_COUNT__ D.O. · __KPI_COUNTRIES_COUNT__ Países</div>
                        <h2 class="font-serif text-3xl text-espresso tracking-tight">Carta Europea de Referencia</h2>
                        <p class="font-serif italic text-sm text-walnut">
                            Explora, filtra por país, denominación, estilo o rango de precio, y navega por páginas o agrupaciones con agilidad
                        </p>
                    </div>
                    <div class="flex flex-wrap items-center gap-3">
                        <span id="catalog-count-label" class="text-xs font-mono text-walnut tabular-nums">__KPI_WINES_COUNT__ vinos</span>
                        <button type="button" id="btn-open-add-wine-modal" class="px-3 py-1.5 bg-bordeaux text-cream text-[11px] font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition shadow-2xs cursor-pointer">
                            + Añadir Vino
                        </button>
                        <button type="button" id="btn-catalog-reset" class="hidden text-xs font-mono text-bordeaux underline underline-offset-4 cursor-pointer">
                            Limpiar filtros
                        </button>
                    </div>
                </div>

                <!-- Scalable Multi-Facet Filter & Organization Workbench -->
                <div class="bg-butter/50 border border-espresso/12 rounded p-4 space-y-3.5">
                    <!-- Row 1: Search, Country, Appellation, Price Band -->
                    <div class="grid grid-cols-1 md:grid-cols-12 gap-3">
                        <div class="md:col-span-4">
                            <label for="catalog-search-input" class="sr-only">Buscar vino o bodega</label>
                            <input id="catalog-search-input" type="search" placeholder="Buscar vino, bodega, país, D.O. o nota..." class="w-full bg-cream border border-espresso/20 rounded px-3 py-2 text-sm text-espresso placeholder:text-walnut/60 focus:border-bordeaux focus:ring-0">
                        </div>
                        <div class="md:col-span-2">
                            <label for="catalog-country-filter" class="sr-only">Filtrar por País</label>
                            <select id="catalog-country-filter" class="w-full bg-cream border border-espresso/20 rounded px-3 py-2 text-sm font-sans text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="">Todos los países (__KPI_COUNTRIES_COUNT__)</option>
                                <option value="España">España</option>
                                <option value="Francia">Francia</option>
                                <option value="Italia">Italia</option>
                                <option value="Inglaterra">Inglaterra</option>
                            </select>
                        </div>
                        <div class="md:col-span-3">
                            <label for="catalog-do-filter" class="sr-only">Filtrar por Denominación de Origen</label>
                            <select id="catalog-do-filter" class="w-full bg-cream border border-espresso/20 rounded px-3 py-2 text-sm font-sans text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="">Todas las Denominaciones (__KPI_REGIONS_COUNT__)</option>
                            </select>
                        </div>
                        <div class="md:col-span-3">
                            <label for="catalog-price-filter" class="sr-only">Filtrar por rango de precio</label>
                            <select id="catalog-price-filter" class="w-full bg-cream border border-espresso/20 rounded px-3 py-2 text-sm font-sans text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="">Todos los precios</option>
                                <option value="0-20">Hasta 20 € · Diario</option>
                                <option value="20-45">20 € - 45 € · Gastronómico</option>
                                <option value="45-90">45 € - 90 € · Reserva</option>
                                <option value="90+">Más de 90 € · Gran Cru</option>
                            </select>
                        </div>
                    </div>

                    <!-- Row 2: Type Facet Pills + Sort, Grouping, View Mode, Page Size -->
                    <div class="flex flex-wrap items-center justify-between gap-3 pt-1 border-t border-espresso/10">
                        <div id="catalog-type-filter" class="flex flex-wrap gap-1.5 text-xs font-mono">
                            <button type="button" data-type="" class="catalog-type-pill is-active px-2.5 py-1 rounded border border-espresso/15 cursor-pointer">Todos</button>
                            <button type="button" data-type="Red" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Tinto</button>
                            <button type="button" data-type="White" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Blanco</button>
                            <button type="button" data-type="Sparkling" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Espumoso</button>
                            <button type="button" data-type="Rose" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Rosado</button>
                            <button type="button" data-type="Fortified" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Generoso</button>
                            <button type="button" data-type="Vermouth" class="catalog-type-pill px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Vermut</button>
                        </div>

                        <div id="catalog-view-controls" class="flex flex-wrap items-center gap-2 text-xs font-mono">
                            <label for="catalog-sort-select" class="sr-only">Ordenar catálogo</label>
                            <select id="catalog-sort-select" class="bg-cream border border-espresso/20 rounded px-2.5 py-1 text-xs font-sans text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="price-asc">Precio: menor a mayor</option>
                                <option value="price-desc">Precio: mayor a menor</option>
                                <option value="vintage-desc">Añada más reciente</option>
                                <option value="name-asc">Nombre (A-Z)</option>
                                <option value="country-do">País y D.O.</option>
                            </select>

                            <label for="catalog-group-select" class="sr-only">Agrupar catálogo</label>
                            <select id="catalog-group-select" class="bg-cream border border-espresso/20 rounded px-2.5 py-1 text-xs font-sans text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="none">Vista Paginada</option>
                                <option value="country">Agrupar por País</option>
                                <option value="appellation">Agrupar por D.O.</option>
                            </select>

                            <label for="catalog-page-size" class="sr-only">Referencias por página</label>
                            <select id="catalog-page-size" class="bg-cream border border-espresso/20 rounded px-2 py-1 text-xs font-mono text-espresso focus:border-bordeaux focus:ring-0">
                                <option value="12">12 / pág</option>
                                <option value="24">24 / pág</option>
                                <option value="48">48 / pág</option>
                            </select>

                            <div role="group" aria-label="Modo de visualización del catálogo" class="inline-flex rounded border border-espresso/15 bg-cream p-0.5 text-[11px]">
                                <button type="button" data-view="cards" class="catalog-view-btn is-active px-2 py-0.5 rounded-xs cursor-pointer">Tarjetas</button>
                                <button type="button" data-view="compact" class="catalog-view-btn px-2 py-0.5 rounded-xs text-walnut hover:text-espresso cursor-pointer">Lista</button>
                            </div>
                        </div>
                    </div>

                    <!-- Active Filter Chips Strip -->
                    <div id="catalog-active-chips" class="hidden flex-wrap items-center gap-2 pt-1 border-t border-espresso/10 text-[11px] font-mono"></div>
                </div>

                <!-- Group Bulk Expand/Collapse Controls (visible in grouped mode) -->
                <div id="catalog-group-toolbar" class="hidden flex-wrap items-center justify-between gap-2 text-xs font-mono text-walnut px-1">
                    <span id="catalog-group-summary" class="tabular-nums"></span>
                    <div class="flex items-center gap-2">
                        <button type="button" id="btn-catalog-expand-all" class="px-2.5 py-1 rounded border border-espresso/15 bg-butter/60 hover:bg-butter text-espresso cursor-pointer">Expandir todo</button>
                        <button type="button" id="btn-catalog-collapse-all" class="px-2.5 py-1 rounded border border-espresso/15 bg-butter/60 hover:bg-butter text-espresso cursor-pointer">Colapsar todo</button>
                    </div>
                </div>

                <!-- Tasting Cards / Compact List / Grouped Container -->
                <div id="catalog-wines-grid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"></div>

                <!-- Scalable Pagination Bar -->
                <nav id="catalog-pagination" aria-label="Paginación del catálogo" class="hidden flex-wrap items-center justify-between gap-3 pt-3 border-t border-espresso/12 text-xs font-mono text-walnut"></nav>
            </section>
        </section>

        <!-- ================================================================== -->
        <!-- TAB 3: DISEÑADOR DE VELADAS (#veladas)                             -->
        <!-- ================================================================== -->
        <section id="panel-veladas" role="tabpanel" aria-labelledby="tab-btn-veladas" class="tab-panel hidden space-y-8">
            <div id="evening-planner-section" class="space-y-8">
                <div class="text-center max-w-2xl mx-auto space-y-2 no-print">
                    <div class="flex items-center justify-center gap-3 text-bordeaux">
                        <span class="h-px w-8 bg-espresso/20"></span>
                        <span class="text-xs font-mono uppercase tracking-wider text-bordeaux">Progresión Enológica</span>
                        <span class="h-px w-8 bg-espresso/20"></span>
                    </div>
                    <h2 class="font-serif text-3xl sm:text-4xl text-espresso tracking-tight">
                        Diseñador Interactivo de Veladas &amp; Carta de Sumiller Imprimible
                    </h2>
                    <p class="font-serif italic text-base text-walnut">
                        Planifica un menú flexible de 3 a 7 pases con progresión enológica óptima, guía de nevera/descorche sin tecnicismos y carta lista para tus invitados
                    </p>
                </div>

                <!-- Paso 1: Elegir la Ocasión (#occasion-selector) -->
                <div class="space-y-3 no-print">
                    <div class="flex items-center justify-between text-xs font-mono text-walnut border-b border-espresso/10 pb-2">
                        <span>Paso 1 · Elige la Ocasión</span>
                        <span id="selected-occasion-label" class="text-bordeaux font-medium">Cena Romántica</span>
                    </div>
                    <div id="occasion-selector" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                        <button type="button" data-occasion="Cena Romántica" class="occasion-btn is-active text-left p-4 rounded border border-bordeaux bg-butter/90 hover:bg-butter transition cursor-pointer">
                            <div class="text-lg mb-1">🕯️</div>
                            <div class="font-serif text-lg text-espresso font-medium">Cena Romántica</div>
                            <p class="text-xs text-walnut mt-1">Elegancia, sutiles matices y conversación pausada.</p>
                        </button>
                        <button type="button" data-occasion="Barbacoa con Amigos" class="occasion-btn text-left p-4 rounded border border-espresso/12 bg-cream hover:bg-butter transition cursor-pointer">
                            <div class="text-lg mb-1">🥩</div>
                            <div class="font-serif text-lg text-espresso font-medium">Barbacoa con Amigos</div>
                            <p class="text-xs text-walnut mt-1">Taninos nobles, fruta madura y brasa intensa.</p>
                        </button>
                        <button type="button" data-occasion="Comida Familiar de Domingo" class="occasion-btn text-left p-4 rounded border border-espresso/12 bg-cream hover:bg-butter transition cursor-pointer">
                            <div class="text-lg mb-1">🥘</div>
                            <div class="font-serif text-lg text-espresso font-medium">Comida Familiar de Domingo</div>
                            <p class="text-xs text-walnut mt-1">Tradición de cuchara, generosidad y sobremesa.</p>
                        </button>
                        <button type="button" data-occasion="Tardeo & Tapas Gourmet" class="occasion-btn text-left p-4 rounded border border-espresso/12 bg-cream hover:bg-butter transition cursor-pointer">
                            <div class="text-lg mb-1">🍷</div>
                            <div class="font-serif text-lg text-espresso font-medium">Tardeo &amp; Tapas Gourmet</div>
                            <p class="text-xs text-walnut mt-1">Burbujas vivas, frescura marina y picoteo selecto.</p>
                        </button>
                    </div>
                </div>

                <!-- Paso 2: Configurar el Menú Flexible (3 a 7 Pases) y Presupuesto Total -->
                <div id="plan-inputs-container" class="bg-butter/40 border border-espresso/12 rounded p-6 space-y-6 no-print">
                    <div class="flex flex-wrap items-center justify-between gap-3 text-xs font-mono text-walnut border-b border-espresso/10 pb-2">
                        <span>Paso 2 · Configura los Pases (de 3 a 7 platos) y el Presupuesto Total</span>
                        <div class="flex items-center gap-3">
                            <span id="plan-courses-count-badge" class="text-bordeaux font-medium">3 Pases · 3 Vinos Maridados</span>
                            <button type="button" id="btn-add-course" class="px-2.5 py-1 rounded border border-bordeaux/40 text-bordeaux hover:bg-bordeaux hover:text-cream transition text-[11px] font-mono cursor-pointer">
                                + Añadir pase
                            </button>
                        </div>
                    </div>

                    <div id="plan-courses-builder" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"></div>

                    <!-- Total Budget Slider & Action Button -->
                    <div class="pt-2 border-t border-espresso/10 flex flex-col md:flex-row md:items-center justify-between gap-6">
                        <div class="space-y-2 flex-1 max-w-md">
                            <div class="flex justify-between items-baseline text-xs font-mono text-walnut">
                                <label id="plan-budget-label" for="plan-budget-slider">Presupuesto total de la velada (3 botellas)</label>
                                <span id="plan-budget-value" class="text-base text-bordeaux font-medium tabular-nums">110 €</span>
                            </div>
                            <input id="plan-budget-slider" type="range" min="45" max="500" step="5" value="110" class="w-full cursor-pointer">
                            <div class="flex justify-between text-[10px] font-mono text-walnut/70">
                                <span>45 €</span>
                                <span>250 €</span>
                                <span>500 €</span>
                            </div>
                        </div>

                        <button type="button" id="btn-generate-menu-plan" class="py-3 px-6 bg-bordeaux text-cream text-xs font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition shadow-sm self-start md:self-auto cursor-pointer">
                            Diseñar Velada de 3 Pases
                        </button>
                    </div>
                </div>

                <!-- Paso 3: Progresión de los 3 Vinos & Curva Sensorial (#menu-plan-results) -->
                <div id="menu-plan-results" class="space-y-8">
                    <!-- Summary Bar -->
                    <div class="bg-butter/70 border border-espresso/15 rounded p-5 space-y-3 no-print">
                        <div class="flex flex-wrap items-baseline justify-between gap-4 border-b border-espresso/10 pb-3">
                            <div class="flex flex-wrap items-center gap-3">
                                <span class="text-xs font-mono text-bordeaux uppercase tracking-wider font-semibold">Balance de Velada</span>
                                <span class="h-3 w-px bg-espresso/20"></span>
                                <span id="plan-ambience-tip" class="text-xs font-serif italic text-walnut">
                                    Ambiente sugerido: Iluminación cálida y música suave.
                                </span>
                            </div>
                            <div class="flex flex-wrap items-center gap-4 text-xs font-mono">
                                <span>Inversión total: <strong id="plan-total-price" class="text-sm text-espresso font-semibold tabular-nums">85.00 €</strong></span>
                                <span class="text-sage">Afinidad media: <strong id="plan-avg-score" class="text-sm font-semibold tabular-nums">95.4%</strong></span>
                                <button type="button" id="btn-add-trio-cellar" class="px-3 py-1 bg-bordeaux text-cream text-[11px] rounded hover:bg-bordeaux/90 transition cursor-pointer">
                                    + Añadir 3 botellas a Bodega
                                </button>
                            </div>
                        </div>
                        <p id="plan-progression-summary" class="text-xs sm:text-sm text-espresso/90 leading-relaxed font-sans">
                            Cargando progresión sommelier...
                        </p>
                    </div>

                    <!-- Sensory Progression Curve Panel -->
                    <div id="progression-chart-panel" class="bg-cream border border-espresso/15 rounded p-5 space-y-3 no-print">
                        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-espresso/10 pb-2">
                            <div>
                                <h3 id="progression-chart-title" class="font-serif text-xl text-espresso">Curva de Progresión Sensorial</h3>
                                <p id="progression-chart-subtitle" class="text-xs text-walnut">Evolución equilibrada de cuerpo, acidez, estructura tánica y crianza a lo largo de la velada</p>
                            </div>
                            <span id="plan-progression-badge" class="text-[11px] font-mono px-2.5 py-1 rounded bg-sage/15 text-sage border border-sage/30">
                                Progresión Validada
                            </span>
                        </div>
                        <div class="relative w-full h-[285px] sm:h-[300px]">
                            <canvas id="progressionChart"></canvas>
                        </div>
                    </div>

                    <!-- 3 Courses Grid (#plan-courses-grid) -->
                    <div id="plan-courses-grid" class="grid grid-cols-1 md:grid-cols-3 gap-6 no-print"></div>

                    <!-- Carta de Velada Imprimible para Invitados (#printable-menu-stage / #printable-menu-card) -->
                    <div id="printable-menu-stage" class="max-w-3xl mx-auto my-6 space-y-4">
                        <div id="printable-menu-card" class="bg-[#FAF6EE] border-2 border-espresso/30 rounded p-8 sm:p-12 space-y-8 shadow-xs">
                            <div class="print-card-header text-center space-y-2 border-b border-espresso/15 pb-6">
                                <div class="flex items-center justify-center gap-3 text-bordeaux">
                                    <span class="h-px w-10 bg-espresso/25"></span>
                                    <span class="text-[11px] font-mono uppercase tracking-widest text-bordeaux font-medium">Carte des Vins &amp; Menu</span>
                                    <span class="h-px w-10 bg-espresso/25"></span>
                                </div>
                                <h3 id="print-card-title" class="font-serif text-3xl sm:text-4xl text-espresso tracking-tight">Cena Romántica</h3>
                                <p id="print-card-subtitle" class="font-serif italic text-sm text-walnut">Maridaje enológico preparado por el Sumiller de Vinum Pulse</p>
                            </div>

                            <div id="print-courses-list" class="space-y-6 divide-y divide-espresso/12"></div>

                            <div id="print-progression-curve-section" class="print-course-block pt-6 border-t border-espresso/15 space-y-3">
                                <div class="print-course-heading flex items-baseline justify-between gap-2">
                                    <span class="text-[10px] font-mono uppercase tracking-widest text-bordeaux font-semibold">Trayectoria Sensorial de la Velada</span>
                                    <span id="print-svg-progression-badge" class="text-[10px] font-mono text-walnut">Progresión Ascendente</span>
                                </div>
                                <div id="print-progression-svg-container" class="w-full"></div>
                            </div>

                            <div class="print-card-footer print-course-block text-center pt-5 border-t border-espresso/15 text-xs font-serif italic text-walnut space-y-1">
                                <p>Vinum Pulse · Caviste &amp; Table · Bodega y Gastronomía Europea</p>
                                <p class="text-[10px] font-mono text-walnut/70 uppercase tracking-widest">Salud y buen provecho</p>
                            </div>
                        </div>

                        <div id="print-controls-bar" class="no-print bg-butter/65 border border-espresso/15 rounded px-4 py-3 flex flex-wrap items-center justify-between gap-3">
                            <div class="flex flex-wrap items-center gap-4">
                                <label for="toggle-print-fit-one-page" class="inline-flex items-center gap-2 text-xs font-mono text-espresso cursor-pointer select-none">
                                    <input type="checkbox" id="toggle-print-fit-one-page" class="accent-bordeaux w-3.5 h-3.5 rounded cursor-pointer" />
                                    <span>Ajustar a 1 página (A4)</span>
                                </label>
                                <label for="toggle-print-include-curve" class="inline-flex items-center gap-2 text-xs font-mono text-walnut cursor-pointer select-none">
                                    <input type="checkbox" id="toggle-print-include-curve" checked class="accent-bordeaux w-3.5 h-3.5 rounded cursor-pointer" />
                                    <span>Incluir curva sensorial</span>
                                </label>
                            </div>
                            <div class="flex flex-wrap items-center gap-2.5">
                                <span id="print-fit-status-badge" class="text-[10px] font-mono px-2.5 py-1 rounded bg-cream border border-espresso/15 text-walnut tabular-nums">
                                    A4 · Flujo natural
                                </span>
                                <button type="button" id="btn-print-menu" onclick="printMenuCard()" class="inline-flex items-center gap-2 py-2 px-5 bg-bordeaux text-cream text-xs font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition shadow-sm cursor-pointer">
                                    <svg class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                                        <polyline points="6 9 6 2 18 2 18 9"></polyline>
                                        <path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path>
                                        <rect x="6" y="14" width="12" height="8"></rect>
                                    </svg>
                                    Imprimir Carta para Invitados
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- ================================================================== -->
        <!-- TAB 4: MI BODEGA (#bodega)                                         -->
        <!-- ================================================================== -->
        <section id="panel-bodega" role="tabpanel" aria-labelledby="tab-btn-bodega" class="tab-panel hidden space-y-8 no-print">
            <div class="flex flex-wrap items-end justify-between gap-4 border-b border-espresso/15 pb-4">
                <div class="space-y-1">
                    <div class="text-xs font-mono text-bordeaux uppercase tracking-wider">Inventario SQLite &amp; Ventanas de Guarda</div>
                    <h2 class="font-serif text-3xl sm:text-4xl text-espresso tracking-tight">
                        Mi Bodega Personal &amp; Analítica de Madurez
                    </h2>
                    <p class="font-serif italic text-base text-walnut">
                        Gestiona tus botellas reales, controla la valoración de tu cava y detecta añadas en su momento óptimo de descorche
                    </p>
                </div>
                <button type="button" id="btn-bodega-add-wine" onclick="openAddWineModal()" class="px-3.5 py-2 bg-cream hover:bg-butter text-bordeaux border border-bordeaux/30 text-xs font-mono rounded transition cursor-pointer">
                    + Añadir Vino al Catálogo
                </button>
            </div>

            <!-- Cellar Analytics KPI Bento Strip -->
            <div id="cellar-analytics-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div class="bg-butter/60 border border-espresso/12 rounded p-4 space-y-1">
                    <div class="text-[11px] font-mono text-walnut uppercase tracking-wider">Stock en Cava</div>
                    <div class="flex items-baseline gap-2">
                        <span id="cellar-kpi-bottles" class="font-serif text-3xl text-espresso tabular-nums">0</span>
                        <span class="text-xs font-mono text-walnut">botellas</span>
                    </div>
                    <div id="cellar-kpi-refs" class="text-xs font-mono text-bordeaux tabular-nums">0 etiquetas distintas</div>
                </div>

                <div class="bg-butter/60 border border-espresso/12 rounded p-4 space-y-1">
                    <div class="text-[11px] font-mono text-walnut uppercase tracking-wider">Valoración &amp; Plusvalía</div>
                    <div id="cellar-kpi-valuation" class="font-serif text-3xl text-espresso tabular-nums">0.00 €</div>
                    <div id="cellar-kpi-avg-price" class="text-xs font-mono text-walnut tabular-nums">Coste: 0.00 € · Media: 0.00 €</div>
                    <div id="cellar-kpi-gain" class="text-[11px] font-mono text-sage tabular-nums">+0.00 € (0.0%)</div>
                </div>

                <div class="bg-butter/60 border border-espresso/12 rounded p-4 space-y-1">
                    <div class="text-[11px] font-mono text-walnut uppercase tracking-wider">Diversificación D.O.</div>
                    <div class="flex items-baseline gap-2">
                        <span id="cellar-kpi-regions" class="font-serif text-3xl text-espresso tabular-nums">0</span>
                        <span class="text-xs font-mono text-walnut">regiones</span>
                    </div>
                    <div id="cellar-style-breakdown" class="text-xs font-mono text-walnut truncate">Sin estilos registrados</div>
                </div>

                <div class="bg-butter/60 border border-espresso/12 rounded p-4 space-y-1">
                    <div class="text-[11px] font-mono text-walnut uppercase tracking-wider">Ventana de Consumo</div>
                    <div id="cellar-kpi-peak" class="font-serif text-3xl text-sage tabular-nums">0 listas</div>
                    <div id="cellar-kpi-peak-detail" class="text-xs font-mono text-walnut">0 prioritarias · 0 en guarda</div>
                </div>
            </div>

            <!-- Cellar Diversification Breakdown & Prioritized Drinking Window Alerts -->
            <div id="cellar-insights-strip" class="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div id="cellar-diversification-panel" class="lg:col-span-6 bg-cream border border-espresso/15 rounded p-5 space-y-4">
                    <div class="flex items-baseline justify-between border-b border-espresso/10 pb-2">
                        <h3 class="font-serif text-xl text-espresso">Diversificación de Cava</h3>
                        <span class="text-[10px] font-mono uppercase tracking-wider text-walnut">País · D.O. · Estilo</span>
                    </div>
                    <div id="cellar-diversification-content" class="space-y-3 text-xs text-walnut">
                        Añade botellas para visualizar el reparto por país, apelación y tipología (incluyendo vermuts).
                    </div>
                </div>

                <div id="cellar-alerts-panel" class="lg:col-span-6 bg-cream border border-espresso/15 rounded p-5 space-y-4">
                    <div class="flex flex-wrap items-center justify-between gap-2 border-b border-espresso/10 pb-2">
                        <h3 class="font-serif text-xl text-espresso">Alertas de Ventana Óptima</h3>
                        <div id="cellar-alert-quick-pills" class="flex flex-wrap gap-1.5 text-[10px] font-mono">
                            <button type="button" data-alert-window="amber" class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-300 cursor-pointer">Prioritario</button>
                            <button type="button" data-alert-window="gold" class="px-2 py-0.5 rounded bg-brass/15 text-brass border border-brass/30 cursor-pointer">Guarda</button>
                            <button type="button" data-alert-window="green" class="px-2 py-0.5 rounded bg-sage/15 text-sage border border-sage/30 cursor-pointer">Óptimo</button>
                        </div>
                    </div>
                    <div id="cellar-alerts-list" class="space-y-2 max-h-[210px] overflow-y-auto pr-1 text-xs text-walnut">
                        Sin alertas activas de descorche.
                    </div>
                </div>
            </div>

            <!-- Asymmetric Cellar Workspace: Add Form (4 cols) + Inventory (8 cols) -->
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                <!-- Left: Add Bottle Form -->
                <form id="cellar-add-form" class="lg:col-span-4 bg-butter/50 border border-espresso/15 rounded p-6 space-y-4">
                    <div class="border-b border-espresso/12 pb-3">
                        <h3 class="font-serif text-2xl text-espresso">Registrar Nueva Botella</h3>
                        <p class="text-xs text-walnut">Añade existencias a la persistencia SQLite de tu cava</p>
                    </div>

                    <div class="space-y-1.5">
                        <label for="cellar-wine-select" class="block text-xs font-mono text-walnut uppercase">Vino del Catálogo</label>
                        <select id="cellar-wine-select" required class="w-full bg-cream border border-espresso/20 rounded p-2.5 text-sm font-sans text-espresso focus:border-bordeaux focus:ring-0"></select>
                    </div>

                    <div class="grid grid-cols-2 gap-3">
                        <div class="space-y-1.5">
                            <label for="cellar-qty-input" class="block text-xs font-mono text-walnut uppercase">Cantidad</label>
                            <input id="cellar-qty-input" type="number" min="1" max="240" value="1" required class="w-full bg-cream border border-espresso/20 rounded p-2 text-sm font-mono text-espresso tabular-nums focus:border-bordeaux focus:ring-0">
                        </div>
                        <div class="space-y-1.5">
                            <label for="cellar-price-input" class="block text-xs font-mono text-walnut uppercase">Precio (€)</label>
                            <input id="cellar-price-input" type="number" min="0" step="0.5" value="25.00" class="w-full bg-cream border border-espresso/20 rounded p-2 text-sm font-mono text-espresso tabular-nums focus:border-bordeaux focus:ring-0">
                        </div>
                    </div>

                    <div class="space-y-1.5">
                        <label for="cellar-location-input" class="block text-xs font-mono text-walnut uppercase">Ubicación en Cava</label>
                        <input id="cellar-location-input" type="text" list="cellar-location-suggestions" value="Bodega Principal" class="w-full bg-cream border border-espresso/20 rounded p-2 text-sm text-espresso focus:border-bordeaux focus:ring-0">
                        <datalist id="cellar-location-suggestions">
                            <option value="Bodega Principal"></option>
                            <option value="Armario Climatizado Balda 1"></option>
                            <option value="Armario Climatizado Balda 2"></option>
                            <option value="Botellero Salón"></option>
                            <option value="Cava Subterránea"></option>
                        </datalist>
                    </div>

                    <div class="space-y-1.5">
                        <label for="cellar-notes-input" class="block text-xs font-mono text-walnut uppercase">Notas de Guarda / Ocasión</label>
                        <textarea id="cellar-notes-input" rows="2" placeholder="Ej. Regalo aniversario, descorchar en invierno..." class="w-full bg-cream border border-espresso/20 rounded p-2 text-sm text-espresso placeholder:text-walnut/50 focus:border-bordeaux focus:ring-0"></textarea>
                    </div>

                    <button type="submit" id="btn-cellar-add" class="w-full py-2.5 px-4 bg-bordeaux text-cream text-xs font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition shadow-xs cursor-pointer">
                        Guardar en Mi Bodega
                    </button>
                </form>

                <!-- Right: Inventory List & Window Filters -->
                <div id="cellar-inventory-panel" class="lg:col-span-8 space-y-4">
                    <div class="flex flex-wrap items-center justify-between gap-3 bg-butter/40 border border-espresso/12 rounded p-3">
                        <input id="cellar-search-input" type="search" placeholder="Filtrar mi bodega por vino, D.O. o balda..." class="flex-1 min-w-[200px] bg-cream border border-espresso/20 rounded px-3 py-1.5 text-xs text-espresso focus:border-bordeaux focus:ring-0">
                        <div id="cellar-window-filter" class="flex flex-wrap gap-1.5 text-[11px] font-mono">
                            <button type="button" data-window="all" class="cellar-filter-btn is-active px-2.5 py-1 rounded border border-espresso/15 cursor-pointer">Todas</button>
                            <button type="button" data-window="ready" class="cellar-filter-btn px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">En Cumbre</button>
                            <button type="button" data-window="priority" class="cellar-filter-btn px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Prioritario</button>
                            <button type="button" data-window="aging" class="cellar-filter-btn px-2.5 py-1 rounded border border-espresso/15 bg-cream text-walnut hover:text-espresso cursor-pointer">Guarda</button>
                        </div>
                    </div>

                    <div id="cellar-inventory-list" class="space-y-3"></div>
                </div>
            </div>
        </section>
    </main>

    <!-- Modal: Alta Manual de Vino en el Catálogo Global -->
    <div id="add-wine-modal" role="dialog" aria-modal="true" aria-labelledby="add-wine-modal-title" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-espresso/45 backdrop-blur-xs no-print">
        <div class="bg-cream border border-espresso/20 rounded shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto p-6 space-y-5">
            <div class="flex items-start justify-between gap-4 border-b border-espresso/15 pb-3">
                <div>
                    <div class="text-[10px] font-mono uppercase tracking-widest text-bordeaux">Catálogo Global SQLite &amp; Motor 5D</div>
                    <h3 id="add-wine-modal-title" class="font-serif text-2xl text-espresso">Añadir Vino al Catálogo</h3>
                </div>
                <button type="button" id="btn-close-add-wine-modal" aria-label="Cerrar modal" class="text-walnut hover:text-espresso font-mono text-lg leading-none px-2 py-1 cursor-pointer">&times;</button>
            </div>

            <form id="add-wine-form" class="space-y-4">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div class="sm:col-span-2 space-y-1">
                        <label for="new-wine-name" class="block text-xs font-mono text-walnut uppercase">Nombre del vino *</label>
                        <input id="new-wine-name" type="text" required placeholder="Ej. Viña Tondonia Reserva" class="w-full bg-[#FAF6EE] border border-espresso/20 rounded px-3 py-2 text-sm text-espresso focus:border-bordeaux focus:ring-0">
                    </div>
                    <div class="space-y-1">
                        <label for="new-wine-vintage" class="block text-xs font-mono text-walnut uppercase">Añada *</label>
                        <input id="new-wine-vintage" type="number" min="1900" max="2100" value="2020" required class="w-full bg-[#FAF6EE] border border-espresso/20 rounded px-3 py-2 text-sm font-mono text-espresso tabular-nums focus:border-bordeaux focus:ring-0">
                    </div>
                </div>

                <div class="space-y-1">
                    <label for="new-wine-winery" class="block text-xs font-mono text-walnut uppercase">Bodega *</label>
                    <input id="new-wine-winery" type="text" list="known-wineries-datalist" required placeholder="Ej. La Rioja Alta, S.A. o Nueva Bodega" class="w-full bg-[#FAF6EE] border border-espresso/20 rounded px-3 py-2 text-sm text-espresso focus:border-bordeaux focus:ring-0">
                    <datalist id="known-wineries-datalist"></datalist>
                    <p id="new-wine-winery-hint" class="text-[11px] font-mono text-walnut/90">
                        Si la bodega ya existe en el catálogo, heredará automáticamente su D.O., país y coordenadas.
                    </p>
                </div>

                <div id="new-wine-location-fields" class="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3 rounded bg-butter/50 border border-espresso/12">
                    <div class="space-y-1">
                        <label for="new-wine-appellation" class="block text-xs font-mono text-walnut uppercase">Denominación / D.O.</label>
                        <input id="new-wine-appellation" type="text" list="known-appellations-datalist" placeholder="Ej. D.O.Ca. Rioja" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-sm text-espresso focus:border-bordeaux focus:ring-0">
                        <datalist id="known-appellations-datalist"></datalist>
                    </div>
                    <div class="space-y-1">
                        <label for="new-wine-country" class="block text-xs font-mono text-walnut uppercase">País</label>
                        <select id="new-wine-country" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-sm text-espresso focus:border-bordeaux focus:ring-0">
                            <option value="">Automático / por D.O.</option>
                            <option value="España">España</option>
                            <option value="Francia">Francia</option>
                            <option value="Italia">Italia</option>
                            <option value="Inglaterra">Inglaterra</option>
                        </select>
                    </div>
                </div>

                <details class="rounded border border-espresso/12 bg-butter/30 p-3 space-y-3">
                    <summary class="text-xs font-mono text-bordeaux cursor-pointer select-none">
                        Detalles enológicos opcionales (análisis 5D automático si se omiten)
                    </summary>
                    <div class="grid grid-cols-2 gap-3 pt-2">
                        <div class="space-y-1">
                            <label for="new-wine-type" class="block text-[11px] font-mono text-walnut uppercase">Tipo</label>
                            <select id="new-wine-type" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-xs text-espresso">
                                <option value="">Inferir automáticamente</option>
                                <option value="Red">Tinto</option>
                                <option value="White">Blanco</option>
                                <option value="Sparkling">Espumoso</option>
                                <option value="Rose">Rosado</option>
                                <option value="Fortified">Generoso</option>
                                <option value="Vermouth">Vermut</option>
                            </select>
                        </div>
                        <div class="space-y-1">
                            <label for="new-wine-price" class="block text-[11px] font-mono text-walnut uppercase">Precio (€)</label>
                            <input id="new-wine-price" type="number" min="1" step="0.5" placeholder="Auto" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-xs font-mono text-espresso tabular-nums">
                        </div>
                    </div>
                    <div class="space-y-1">
                        <label for="new-wine-tagline" class="block text-[11px] font-mono text-walnut uppercase">Tagline sensorial</label>
                        <input id="new-wine-tagline" type="text" placeholder="Opcional · Se genera automáticamente" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-xs text-espresso">
                    </div>
                    <div class="space-y-1">
                        <label for="new-wine-notes" class="block text-[11px] font-mono text-walnut uppercase">Notas de cata</label>
                        <textarea id="new-wine-notes" rows="2" placeholder="Opcional · Se genera automáticamente" class="w-full bg-cream border border-espresso/20 rounded px-2.5 py-1.5 text-xs text-espresso"></textarea>
                    </div>
                </details>

                <p id="add-wine-error" class="hidden text-xs font-mono text-bordeaux bg-butter px-3 py-2 rounded border border-bordeaux/30"></p>

                <div class="flex items-center justify-end gap-3 pt-2 border-t border-espresso/12">
                    <button type="button" id="btn-cancel-add-wine" class="px-4 py-2 text-xs font-mono text-walnut hover:text-espresso border border-espresso/15 rounded cursor-pointer">Cancelar</button>
                    <button type="submit" id="btn-submit-add-wine" class="px-5 py-2 bg-bordeaux text-cream text-xs font-mono uppercase tracking-wider rounded hover:bg-bordeaux/90 transition cursor-pointer">Analizar y Guardar Vino</button>
                </div>
            </form>
        </div>
    </div>

    <!-- Non-intrusive Toast Notification Container -->
    <div id="toast-container" aria-live="polite" class="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm w-[calc(100%-2.5rem)] pointer-events-none no-print"></div>

    <footer class="max-w-6xl w-full mx-auto px-4 sm:px-8 pb-8 pt-4 border-t border-espresso/10 text-center text-xs font-serif italic text-walnut no-print">
        Vinum Pulse · Atlas Cartográfico de Terroirs · Radar de Cata 5D · Diseñador de Veladas &amp; Bodega SQLite
    </footer>

    <script>
        const VALID_TABS = ["atlas", "carte", "veladas", "bodega"];
        let activeTab = "atlas";

        let allDishes = [];
        let allWines = [];
        let allRegions = [];
        let cellarItems = [];
        let cellarAnalytics = null;
        let atlasFeatures = [];

        let selectedDishId = "chuleton-brasa";
        let selectedCountry = "";
        let selectedAtlasWineType = "";
        let selectedDo = "";
        let activeAtlasLayer = "wineries";
        let activeAtlasFeature = null;
        let preferredType = null;
        let preferredCountry = null;
        let currentPairingRec = null;

        const EUROPE_DEFAULT_VIEW = {
            center: [44.2, 4.5],
            zoom: 4.25,
            bounds: [[36.0, -9.5], [52.0, 18.5]]
        };
        const COUNTRY_BOUNDS = {
            "": [[36.0, -9.5], [52.0, 18.5]],
            "España": [[36.0, -9.5], [43.5, 3.2]],
            "Francia": [[42.3, -2.5], [50.2, 8.2]],
            "Italia": [[36.6, 7.0], [47.0, 18.5]],
            "Inglaterra": [[50.4, -2.2], [51.8, 1.8]]
        };

        let radarChartInstance = null;
        let radarChart = null; // Atlas 5D Sensory Comparison Radar
        let progressionChart = null; // Veladas 3-Course Progression Curve

        let leafletMap = null;
        let atlasMap = null; // Alias for lifecycle invalidation
        let activeTileLayer = null;
        let activeBasemapId = "osm-editorial";
        let consecutiveTileErrors = 0;
        const MAX_CONSECUTIVE_TILE_ERRORS = 4;
        let mapMarkers = [];
        let atlasNeedsInitialCenter = false;

        const BASEMAP_PROVIDERS = {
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

        let expandedCategory = null;
        let selectedOccasion = "Cena Romántica";
        let catalogSearchQuery = "";
        let catalogCountryFilter = "";
        let catalogDoFilter = "";
        let catalogTypeFilter = "";
        let catalogPriceFilter = "";
        let catalogSortOrder = "price-asc";
        let catalogGroupMode = "none";
        let catalogViewMode = "cards";
        let catalogPageSize = 12;
        let catalogCurrentPage = 1;
        let catalogExpandedGroups = new Set();
        let highlightedCatalogWineId = "";
        let cellarSearchQuery = "";
        let cellarWindowFilter = "all";

        const CANONICAL_CATEGORIES = [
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

        function escapeHtml(value) {
            if (value === null || value === undefined) return "";
            return String(value)
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/"/g, "&quot;")
                .replace(/'/g, "&#39;");
        }

        function getCategoryForDish(dish) {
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

        /* --- 4-Tab SPA Navigation & URL Hash Deep Linking --- */

        function resolveTabFromHash(hashValue) {
            const cleaned = (hashValue || "").replace(/^#/, "").trim().toLowerCase();
            return VALID_TABS.includes(cleaned) ? cleaned : "atlas";
        }

        function switchTab(tabId, updateHash = true) {
            const targetTab = VALID_TABS.includes(tabId) ? tabId : "atlas";
            activeTab = targetTab;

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
                    if (atlasMap) {
                        atlasMap.invalidateSize();
                        if (atlasNeedsInitialCenter) {
                            fitAtlasToCurrentScope(false);
                            atlasNeedsInitialCenter = false;
                        }
                    }
                    if (radarChart) radarChart.resize();
                }, 60);
            } else if (targetTab === "carte") {
                setTimeout(() => {
                    if (radarChartInstance) radarChartInstance.resize();
                }, 60);
            } else if (targetTab === "veladas") {
                setTimeout(() => {
                    if (progressionChart) progressionChart.resize();
                    if (printFitOnePage) recalculatePrintOnePageScale();
                }, 60);
            }
        }

        function setupTabKeyboardNavigation() {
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

        /* --- Non-intrusive Toast Notification System --- */

        function showToast(message, options = {}) {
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

        /* --- Initialization --- */

        async function init() {
            setupTabKeyboardNavigation();
            window.addEventListener("hashchange", () => {
                switchTab(resolveTabFromHash(window.location.hash), false);
            });

            const initialTab = resolveTabFromHash(window.location.hash);
            switchTab(initialTab, false);

            try {
                const [resDishes, resWines, resRegions] = await Promise.all([
                    fetch("/api/v1/dishes"),
                    fetch("/api/v1/wines?limit=500"),
                    fetch("/api/v1/regions")
                ]);
                allDishes = await resDishes.json();
                allWines = await resWines.json();
                allRegions = await resRegions.json();

                updateCatalogGlobalKpis();
                populateAtlasDishSelect();
                populateCatalogFilters();
                renderWineCatalog();

                renderActiveDishChip();
                renderDishes();
                setupEventListeners();
                fetchRecommendation();

                populatePlannerSelects();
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

        function updateCatalogGlobalKpis() {
            const winesEl = document.getElementById("kpi-wines-count");
            const regionsEl = document.getElementById("kpi-regions-count");
            const badgeEl = document.getElementById("atlas-status-badge");
            if (winesEl) winesEl.textContent = `${allWines.length} Vinos`;
            if (regionsEl) regionsEl.textContent = `${allRegions.length} D.O.`;
            if (badgeEl && !selectedCountry && !selectedAtlasWineType) {
                badgeEl.textContent = `${allRegions.length} Regiones · ${allWines.length} Bodegas`;
            }
        }

        function showError(msg) {
            const banner = document.getElementById("error-banner");
            document.getElementById("error-message").textContent = msg;
            banner.classList.remove("hidden");
        }

        function hideError() {
            document.getElementById("error-banner").classList.add("hidden");
        }

        /* --- La Carte & Pairing Engine --- */

        function renderActiveDishChip() {
            const cur = allDishes.find(d => d.id === selectedDishId);
            if (!cur) return;
            const cat = getCategoryForDish(cur);
            document.getElementById("active-dish-category").textContent = cat;
            document.getElementById("active-dish-name").textContent = cur.name;
            document.getElementById("active-dish-desc").textContent = cur.description || "";
        }

        function renderDishes() {
            const grid = document.getElementById("dish-grid");
            document.getElementById("dish-counter").textContent = `${allDishes.length} platos`;

            const grouped = {};
            CANONICAL_CATEGORIES.forEach(cat => { grouped[cat] = []; });
            allDishes.forEach(dish => {
                const cat = getCategoryForDish(dish);
                if (!grouped[cat]) grouped[cat] = [];
                grouped[cat].push(dish);
            });

            grid.innerHTML = CANONICAL_CATEGORIES.filter(cat => grouped[cat] && grouped[cat].length > 0).map(catName => {
                const dishes = grouped[catName];
                const isExpanded = expandedCategory === catName;
                return `
                    <div class="carte-section rounded border border-espresso/12 overflow-hidden bg-cream/60 transition">
                        <button type="button" class="carte-section-header w-full flex items-center justify-between py-2.5 px-3 bg-butter/40 hover:bg-butter/80 transition text-left cursor-pointer" data-category="${escapeHtml(catName)}">
                            <div class="flex items-center gap-2">
                                <span class="font-serif text-base text-espresso">${escapeHtml(catName)}</span>
                                <span class="text-[10px] font-mono text-walnut tabular-nums">(${dishes.length})</span>
                            </div>
                            <span class="text-xs font-mono text-bordeaux transform transition-transform duration-200 ${isExpanded ? 'rotate-180' : ''}">▾</span>
                        </button>
                        <div class="carte-section-body ${isExpanded ? 'block' : 'hidden'} divide-y divide-espresso/10 border-t border-espresso/10 bg-cream">
                            ${dishes.map(dish => {
                                const isActive = dish.id === selectedDishId;
                                return `
                                    <button type="button" data-dish-id="${escapeHtml(dish.id)}" class="dish-row w-full text-left py-2.5 px-3 rounded-none cursor-pointer ${isActive ? 'is-active bg-butter/80' : 'hover:bg-butter/40'}">
                                        <div class="flex items-baseline justify-between gap-2">
                                            <span class="font-serif text-lg ${isActive ? 'text-bordeaux font-medium' : 'text-espresso'}">${escapeHtml(dish.name)}</span>
                                            <span class="text-[10px] font-mono text-walnut shrink-0">${escapeHtml(dish.suggested_wine_type || '')}</span>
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
                    expandedCategory = (expandedCategory === cat) ? null : cat;
                    renderDishes();
                });
            });

            grid.querySelectorAll(".dish-row").forEach(el => {
                el.addEventListener("click", () => {
                    selectedDishId = el.getAttribute("data-dish-id");
                    expandedCategory = null;
                    renderActiveDishChip();
                    renderDishes();
                    fetchRecommendation();
                    const atlasDishSel = document.getElementById("atlas-radar-dish-select");
                    if (atlasDishSel) {
                        atlasDishSel.value = selectedDishId;
                        if (activeAtlasFeature) updateAtlasRadar(activeAtlasFeature);
                    }
                });
            });
        }

        function toggleTastingNotes() {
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

        function setupEventListeners() {
            const slider = document.getElementById("budget-slider");
            const valLabel = document.getElementById("budget-value");
            slider.addEventListener("input", (e) => {
                valLabel.textContent = `${e.target.value} €`;
            });
            slider.addEventListener("change", () => fetchRecommendation());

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
                    preferredType = btn.getAttribute("data-type") || null;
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
                    preferredCountry = btn.getAttribute("data-country") || null;
                    fetchRecommendation();
                });
            });

            document.getElementById("btn-expand-carte")?.addEventListener("click", () => {
                const cur = allDishes.find(d => d.id === selectedDishId);
                const cat = getCategoryForDish(cur);
                expandedCategory = (expandedCategory === cat) ? null : cat;
                renderDishes();
            });

            document.getElementById("btn-toggle-tasting-notes")?.addEventListener("click", toggleTastingNotes);

            // Atlas layer toggles
            document.querySelectorAll(".atlas-layer-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    const layer = btn.getAttribute("data-layer") || "wineries";
                    if (layer === activeAtlasLayer) return;
                    activeAtlasLayer = layer;
                    document.querySelectorAll(".atlas-layer-btn").forEach(b => {
                        b.classList.toggle("is-active", b === btn);
                        b.classList.toggle("text-walnut", b !== btn);
                    });
                    loadAtlasLayer(layer);
                });
            });

            // Atlas zero-key basemap provider switcher
            document.querySelectorAll(".atlas-basemap-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    const providerId = btn.getAttribute("data-basemap") || "osm-editorial";
                    switchBasemapProvider(providerId);
                });
            });

            // Atlas radar sync & dish comparison selector
            document.getElementById("btn-sync-radar")?.addEventListener("click", () => {
                if (activeAtlasFeature) {
                    updateAtlasRadar(activeAtlasFeature);
                    document.getElementById("atlas-radar-panel")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
                    showToast(`Perfil 5D de ${activeAtlasFeature.properties.name} proyectado en el Radar`);
                }
            });

            document.getElementById("atlas-radar-dish-select")?.addEventListener("change", () => {
                if (activeAtlasFeature) updateAtlasRadar(activeAtlasFeature);
            });

            // Contextual Bridges: Atlas -> La Carte / Mi Bodega
            document.getElementById("btn-atlas-to-carte")?.addEventListener("click", () => {
                if (activeAtlasFeature) bridgeAtlasToCarte(activeAtlasFeature);
            });

            document.getElementById("btn-atlas-to-bodega")?.addEventListener("click", () => {
                if (activeAtlasFeature) bridgeAtlasToBodega(activeAtlasFeature);
            });

            // Contextual Bridges: Pairing Result -> Mi Bodega / Veladas / Atlas
            document.getElementById("btn-pairing-add-cellar")?.addEventListener("click", () => {
                if (currentPairingRec && currentPairingRec.primary_wine) {
                    quickAddWineToCellar(currentPairingRec.primary_wine.id, "La Carte");
                }
            });

            document.getElementById("btn-pairing-plan-velada")?.addEventListener("click", () => {
                bridgePairingToVeladas();
            });

            document.getElementById("btn-pairing-view-atlas")?.addEventListener("click", () => {
                if (currentPairingRec && currentPairingRec.primary_wine) {
                    bridgeWineToAtlas(currentPairingRec.primary_wine.id);
                }
            });

            // Country Quick-Select Pills (European Atlas)
            document.querySelectorAll(".country-pill").forEach(btn => {
                btn.addEventListener("click", () => {
                    const country = btn.getAttribute("data-country") || "";
                    filterAtlasByCountry(country, btn);
                });
            });

            // Wine Type Quick-Select Pills (European Atlas)
            document.querySelectorAll(".atlas-type-pill").forEach(btn => {
                btn.addEventListener("click", () => {
                    const wineType = btn.getAttribute("data-wine-type") || "";
                    filterAtlasByWineType(wineType, btn);
                });
            });

            // Wine Catalog Search, Multi-Facet Filters, Grouping & Pagination
            document.getElementById("catalog-search-input")?.addEventListener("input", (e) => {
                catalogSearchQuery = e.target.value.trim();
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.getElementById("catalog-country-filter")?.addEventListener("change", (e) => {
                catalogCountryFilter = e.target.value;
                catalogDoFilter = "";
                catalogCurrentPage = 1;
                populateCatalogFilters();
                renderWineCatalog();
            });
            document.getElementById("catalog-do-filter")?.addEventListener("change", (e) => {
                catalogDoFilter = e.target.value;
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.getElementById("catalog-price-filter")?.addEventListener("change", (e) => {
                catalogPriceFilter = e.target.value;
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.getElementById("catalog-sort-select")?.addEventListener("change", (e) => {
                catalogSortOrder = e.target.value;
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.getElementById("catalog-group-select")?.addEventListener("change", (e) => {
                catalogGroupMode = e.target.value;
                catalogExpandedGroups.clear();
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.getElementById("catalog-page-size")?.addEventListener("change", (e) => {
                catalogPageSize = parseInt(e.target.value, 10) || 12;
                catalogCurrentPage = 1;
                renderWineCatalog();
            });
            document.querySelectorAll(".catalog-view-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    catalogViewMode = btn.getAttribute("data-view") || "cards";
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
                    if (key) catalogExpandedGroups.add(key);
                });
                renderWineCatalog();
            });
            document.getElementById("btn-catalog-collapse-all")?.addEventListener("click", () => {
                catalogExpandedGroups.clear();
                catalogExpandedGroups.add("__NONE__");
                renderWineCatalog();
            });
            document.getElementById("btn-catalog-reset")?.addEventListener("click", () => {
                resetCatalogFilters();
            });

            // Evening Planner listeners
            document.querySelectorAll(".occasion-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    document.querySelectorAll(".occasion-btn").forEach(b => {
                        b.classList.remove("is-active", "border-bordeaux", "bg-butter/90");
                        b.classList.add("border-espresso/12", "bg-cream");
                    });
                    btn.classList.add("is-active", "border-bordeaux", "bg-butter/90");
                    btn.classList.remove("border-espresso/12", "bg-cream");
                    selectedOccasion = btn.getAttribute("data-occasion");
                    document.getElementById("selected-occasion-label").textContent = selectedOccasion;
                    document.getElementById("print-card-title").textContent = selectedOccasion;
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

            document.getElementById("btn-add-trio-cellar")?.addEventListener("click", async () => {
                await addCurrentMenuTrioToCellar();
            });

            document.getElementById("toggle-print-fit-one-page")?.addEventListener("change", (e) => {
                printFitOnePage = Boolean(e.target.checked);
                syncPrintLayoutOptions();
            });
            document.getElementById("toggle-print-include-curve")?.addEventListener("change", (e) => {
                printIncludeCurve = Boolean(e.target.checked);
                syncPrintLayoutOptions();
            });
            window.addEventListener("beforeprint", () => syncPrintLayoutOptions());
            window.addEventListener("resize", () => {
                if (printFitOnePage) recalculatePrintOnePageScale();
            });

            // Cellar Form & Filter listeners
            document.getElementById("cellar-wine-select")?.addEventListener("change", (e) => {
                const w = allWines.find(x => x.id === e.target.value);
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
                cellarSearchQuery = e.target.value.trim().toLowerCase();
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
                    setCellarWindowFilter(cellarWindowFilter === target ? "all" : target);
                });
            });

            // Add Wine Global Modal listeners
            document.getElementById("btn-open-add-wine-modal")?.addEventListener("click", openAddWineModal);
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

        async function fetchRecommendation() {
            hideError();
            const budget = parseFloat(document.getElementById("budget-slider").value);
            const payload = {
                dish_id: selectedDishId,
                max_budget_eur: budget,
                preferred_type: preferredType,
                preferred_country: preferredCountry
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
                currentPairingRec = data;
                updateUI(data);
            } catch (err) {
                showError("Error de conexión con el motor de maridaje.");
                console.error("Error fetching recommendation:", err);
            }
        }

        function getBottleSilhouette(wine) {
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

        function renderBottleVisual(wine) {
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
                        ${line2 ? `<text x="${labelWidth / 2}" y="26" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="4.6" fill="#231B16">${escapeHtml(line2)}</text>` : ''}

                        <text x="${labelWidth / 2}" y="${line2 ? 34 : 30}" text-anchor="middle" font-family="'Instrument Serif', Georgia, serif" font-size="3.8" font-style="italic" fill="#6A5A4F">${wineryText}</text>

                        <text x="${labelWidth / 2}" y="${labelHeight - 12}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="3.6" fill="#231B16" font-weight="500">AÑADA ${escapeHtml(wine.vintage)}</text>
                        <text x="${labelWidth / 2}" y="${labelHeight - 4}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="2.6" fill="#9C6F38" letter-spacing="0.2">${escapeHtml(silhouette.toUpperCase())}</text>
                    </g>
                </svg>
            `;
        }

        function updateUI(rec) {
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
                        if (wid) quickAddWineToCellar(wid, "La Carte");
                    });
                });
            } else {
                altGrid.innerHTML = `<p class="py-2 text-xs text-walnut italic">Sin alternativas adicionales bajo este presupuesto.</p>`;
            }

            renderRadarChart(rec.target_sensory, wine.sensory);
        }

        function buildRadarConfig(target, wineSensory, wineLabel, targetLabel) {
            const labels = ['Cuerpo', 'Acidez', 'Taninos', 'Fruta', 'Madera'];
            const targetData = [target.body, target.acidity, target.tannins, target.fruit, target.oak];
            const wineData = [wineSensory.body, wineSensory.acidity, wineSensory.tannins, wineSensory.fruit, wineSensory.oak];

            return {
                type: 'radar',
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: wineLabel,
                            data: wineData,
                            backgroundColor: 'rgba(107, 29, 40, 0.14)',
                            borderColor: '#6B1D28',
                            pointBackgroundColor: '#6B1D28',
                            pointBorderColor: '#F7F2E8',
                            borderWidth: 2
                        },
                        {
                            label: targetLabel,
                            data: targetData,
                            backgroundColor: 'rgba(156, 111, 56, 0.12)',
                            borderColor: '#9C6F38',
                            pointBackgroundColor: '#9C6F38',
                            pointBorderColor: '#F7F2E8',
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
                            angleLines: { color: 'rgba(35, 27, 22, 0.1)' },
                            grid: { color: 'rgba(35, 27, 22, 0.1)' },
                            pointLabels: {
                                color: '#6A5A4F',
                                font: { family: '"Work Sans", sans-serif', size: 11, weight: '500' }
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

        function renderRadarChart(target, wineSensory) {
            const canvas = document.getElementById('radarChart');
            if (!canvas || typeof Chart === "undefined") return;
            const ctx = canvas.getContext('2d');
            if (radarChartInstance) radarChartInstance.destroy();
            radarChartInstance = new Chart(ctx, buildRadarConfig(target, wineSensory, 'Vino Seleccionado', 'Demanda del Plato'));
        }

        /* --- Scalable Searchable, Filterable, Groupable & Paginated Wine Catalog (Tab 2) --- */

        function populateCatalogFilters() {
            const countrySelect = document.getElementById("catalog-country-filter");
            if (countrySelect && allWines.length > 0) {
                const countryCounts = {};
                allWines.forEach(w => {
                    const c = w.country || "España";
                    countryCounts[c] = (countryCounts[c] || 0) + 1;
                });
                const countries = Object.keys(countryCounts).sort();
                countrySelect.innerHTML = `<option value="">Todos los países (${countries.length})</option>` +
                    countries.map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)} (${countryCounts[c]})</option>`).join("");
                countrySelect.value = catalogCountryFilter;
            }

            const select = document.getElementById("catalog-do-filter");
            if (!select) return;
            const pool = catalogCountryFilter
                ? allWines.filter(w => w.country === catalogCountryFilter)
                : allWines;
            const doCounts = {};
            pool.forEach(w => {
                doCounts[w.appellation] = (doCounts[w.appellation] || 0) + 1;
            });
            const dos = Object.keys(doCounts).sort();
            select.innerHTML = `<option value="">Todas las Denominaciones (${dos.length})</option>` +
                dos.map(d => `<option value="${escapeHtml(d)}">${escapeHtml(d)} (${doCounts[d]})</option>`).join("");
            select.value = catalogDoFilter;
        }

        function resetCatalogFilters() {
            catalogSearchQuery = "";
            catalogCountryFilter = "";
            catalogDoFilter = "";
            catalogTypeFilter = "";
            catalogPriceFilter = "";
            catalogCurrentPage = 1;
            catalogExpandedGroups.clear();
            highlightedCatalogWineId = "";
            const searchEl = document.getElementById("catalog-search-input");
            const countryEl = document.getElementById("catalog-country-filter");
            const doEl = document.getElementById("catalog-do-filter");
            const priceEl = document.getElementById("catalog-price-filter");
            if (searchEl) searchEl.value = "";
            if (countryEl) countryEl.value = "";
            if (priceEl) priceEl.value = "";
            populateCatalogFilters();
            if (doEl) doEl.value = "";
            renderCatalogTypePills(allWines);
            renderWineCatalog();
        }

        function translateWineType(t) {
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

        function matchesCatalogPriceBand(price, band) {
            if (!band) return true;
            if (band === "0-20") return price <= 20;
            if (band === "20-45") return price > 20 && price <= 45;
            if (band === "45-90") return price > 45 && price <= 90;
            if (band === "90+") return price > 90;
            return true;
        }

        function filterWinesBase(ignoreType = false) {
            const q = catalogSearchQuery.toLowerCase();
            return allWines.filter(w => {
                if (catalogCountryFilter && w.country !== catalogCountryFilter) return false;
                if (catalogDoFilter && w.appellation !== catalogDoFilter) return false;
                if (!ignoreType && catalogTypeFilter && w.wine_type !== catalogTypeFilter) return false;
                if (catalogPriceFilter && !matchesCatalogPriceBand(w.price_eur || 0, catalogPriceFilter)) return false;
                if (q) {
                    const haystack = `${w.name} ${w.winery} ${w.appellation} ${w.country || ""} ${w.classification || ""} ${w.tagline || ""} ${w.tasting_notes || ""}`.toLowerCase();
                    if (!haystack.includes(q)) return false;
                }
                return true;
            });
        }

        function sortCatalogWines(list) {
            return [...list].sort((a, b) => {
                if (catalogSortOrder === "price-desc") return b.price_eur - a.price_eur;
                if (catalogSortOrder === "vintage-desc") return b.vintage - a.vintage;
                if (catalogSortOrder === "name-asc") return a.name.localeCompare(b.name);
                if (catalogSortOrder === "country-do") {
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
                const isActive = catalogTypeFilter === t;
                const activeCls = isActive ? "is-active" : "bg-cream text-walnut hover:text-espresso";
                return `<button type="button" data-type="${escapeHtml(t)}" class="catalog-type-pill ${activeCls} px-2.5 py-1 rounded border border-espresso/15 cursor-pointer tabular-nums">${escapeHtml(label)} <span class="opacity-75">(${count})</span></button>`;
            }).join("");

            container.querySelectorAll(".catalog-type-pill").forEach(btn => {
                btn.addEventListener("click", () => {
                    catalogTypeFilter = btn.getAttribute("data-type") || "";
                    catalogCurrentPage = 1;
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
            if (catalogSearchQuery) chips.push({ key: "search", label: `Búsqueda: «${catalogSearchQuery}»` });
            if (catalogCountryFilter) chips.push({ key: "country", label: `País: ${catalogCountryFilter}` });
            if (catalogDoFilter) chips.push({ key: "do", label: `D.O.: ${catalogDoFilter}` });
            if (catalogTypeFilter) chips.push({ key: "type", label: `Estilo: ${translateWineType(catalogTypeFilter)}` });
            if (catalogPriceFilter) chips.push({ key: "price", label: `Precio: ${priceLabels[catalogPriceFilter] || catalogPriceFilter}` });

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
                        catalogSearchQuery = "";
                        const el = document.getElementById("catalog-search-input");
                        if (el) el.value = "";
                    } else if (key === "country") {
                        catalogCountryFilter = "";
                        catalogDoFilter = "";
                        populateCatalogFilters();
                    } else if (key === "do") {
                        catalogDoFilter = "";
                        const el = document.getElementById("catalog-do-filter");
                        if (el) el.value = "";
                    } else if (key === "type") {
                        catalogTypeFilter = "";
                    } else if (key === "price") {
                        catalogPriceFilter = "";
                        const el = document.getElementById("catalog-price-filter");
                        if (el) el.value = "";
                    }
                    catalogCurrentPage = 1;
                    renderWineCatalog();
                });
            });
        }

        function buildWineCardHtml(w) {
            const isHighlighted = highlightedCatalogWineId && w.id === highlightedCatalogWineId;
            const s = w.sensory || { body: 5, acidity: 5, tannins: 5 };
            return `
                <article data-catalog-wine-id="${escapeHtml(w.id)}" class="bg-cream border ${isHighlighted ? 'border-2 border-bordeaux ring-2 ring-bordeaux/20' : 'border-espresso/15'} rounded p-5 flex flex-col justify-between gap-4 shadow-2xs hover:border-bordeaux/45 transition">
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
            const isHighlighted = highlightedCatalogWineId && w.id === highlightedCatalogWineId;
            const s = w.sensory || { body: 5, acidity: 5, tannins: 5 };
            return `
                <article data-catalog-wine-id="${escapeHtml(w.id)}" class="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition ${isHighlighted ? 'bg-butter/90 ring-2 ring-inset ring-bordeaux/40' : 'hover:bg-butter/40'}">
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
            if (catalogViewMode === "compact") {
                return `<div class="bg-cream border border-espresso/15 rounded divide-y divide-espresso/10 overflow-hidden">${items.map(buildWineCompactRowHtml).join("")}</div>`;
            }
            return `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">${items.map(buildWineCardHtml).join("")}</div>`;
        }

        function buildPaginationModel(currentPage, totalPages) {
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

        function renderCatalogPaginationBar(totalFiltered, totalPages, startIdx, endIdx) {
            const nav = document.getElementById("catalog-pagination");
            if (!nav) return;
            if (catalogGroupMode !== "none" || totalFiltered === 0) {
                nav.classList.add("hidden");
                nav.classList.remove("flex");
                nav.innerHTML = "";
                return;
            }
            nav.classList.remove("hidden");
            nav.classList.add("flex");

            const pageTokens = buildPaginationModel(catalogCurrentPage, totalPages);
            const pageButtons = pageTokens.map(token => {
                if (token === "…") {
                    return `<span class="px-1.5 text-walnut/70">…</span>`;
                }
                const isCur = token === catalogCurrentPage;
                return `<button type="button" data-page="${token}" class="catalog-page-btn ${isCur ? 'is-active' : 'bg-cream text-espresso hover:bg-butter'} min-w-[30px] h-7 px-2 rounded border border-espresso/15 cursor-pointer tabular-nums">${token}</button>`;
            }).join("");

            nav.innerHTML = `
                <div class="tabular-nums">
                    Mostrando <strong>${startIdx + 1}-${endIdx}</strong> de <strong>${totalFiltered}</strong> referencias · Página ${catalogCurrentPage} de ${totalPages}
                </div>
                <div class="flex flex-wrap items-center gap-1.5">
                    <button type="button" data-page="${catalogCurrentPage - 1}" ${catalogCurrentPage <= 1 ? 'disabled' : ''} class="px-2.5 h-7 rounded border border-espresso/15 bg-cream text-espresso hover:bg-butter disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer">
                        ← Anterior
                    </button>
                    ${pageButtons}
                    <button type="button" data-page="${catalogCurrentPage + 1}" ${catalogCurrentPage >= totalPages ? 'disabled' : ''} class="px-2.5 h-7 rounded border border-espresso/15 bg-cream text-espresso hover:bg-butter disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer">
                        Siguiente →
                    </button>
                </div>
            `;

            nav.querySelectorAll("[data-page]").forEach(btn => {
                btn.addEventListener("click", () => {
                    const targetPage = parseInt(btn.getAttribute("data-page") || "1", 10);
                    if (targetPage >= 1 && targetPage <= totalPages && targetPage !== catalogCurrentPage) {
                        catalogCurrentPage = targetPage;
                        renderWineCatalog();
                        document.getElementById("catalog-section")?.scrollIntoView({ behavior: "smooth", block: "start" });
                    }
                });
            });
        }

        function bindCatalogCardActions(container) {
            container.querySelectorAll('button[data-action="add-cellar"]').forEach(btn => {
                btn.addEventListener("click", () => {
                    quickAddWineToCellar(btn.getAttribute("data-wine-id"), "Catálogo");
                });
            });
            container.querySelectorAll('button[data-action="view-atlas"]').forEach(btn => {
                btn.addEventListener("click", () => {
                    bridgeWineToAtlas(btn.getAttribute("data-wine-id"));
                });
            });
        }

        function renderWineCatalog() {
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
                countEl.textContent = `Mostrando ${filtered.length} de ${allWines.length} vinos`;
            }
            if (resetBtn) {
                const hasFilter = Boolean(catalogSearchQuery || catalogCountryFilter || catalogDoFilter || catalogTypeFilter || catalogPriceFilter || highlightedCatalogWineId);
                resetBtn.classList.toggle("hidden", !hasFilter);
            }
            if (pageSizeSel) {
                pageSizeSel.disabled = catalogGroupMode !== "none";
                pageSizeSel.classList.toggle("opacity-50", catalogGroupMode !== "none");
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

            if (catalogGroupMode !== "none") {
                const groupsMap = new Map();
                filtered.forEach(w => {
                    const key = catalogGroupMode === "country" ? (w.country || "España") : (w.appellation || "Sin D.O.");
                    if (!groupsMap.has(key)) groupsMap.set(key, []);
                    groupsMap.get(key).push(w);
                });
                const groupKeys = Array.from(groupsMap.keys()).sort((a, b) => a.localeCompare(b));

                if (highlightedCatalogWineId) {
                    const hw = filtered.find(w => w.id === highlightedCatalogWineId);
                    if (hw) {
                        const hKey = catalogGroupMode === "country" ? (hw.country || "España") : (hw.appellation || "Sin D.O.");
                        catalogExpandedGroups.add(hKey);
                    }
                } else if (catalogExpandedGroups.size === 0 && groupKeys.length > 0) {
                    catalogExpandedGroups.add(groupKeys[0]);
                }

                if (groupToolbar) {
                    groupToolbar.classList.remove("hidden");
                    groupToolbar.classList.add("flex");
                }
                if (groupSummary) {
                    const labelKind = catalogGroupMode === "country" ? "países" : "denominaciones";
                    groupSummary.textContent = `${groupKeys.length} ${labelKind} · ${filtered.length} referencias`;
                }

                grid.className = "space-y-3";
                grid.innerHTML = groupKeys.map(key => {
                    const items = groupsMap.get(key) || [];
                    const isOpen = catalogExpandedGroups.has(key);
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
                                    <span class="text-bordeaux transform transition-transform duration-150 ${isOpen ? 'rotate-180' : ''}">▾</span>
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
                        catalogExpandedGroups.delete("__NONE__");
                        if (catalogExpandedGroups.has(key)) catalogExpandedGroups.delete(key);
                        else catalogExpandedGroups.add(key);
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

            const totalPages = Math.max(1, Math.ceil(filtered.length / catalogPageSize));
            if (highlightedCatalogWineId) {
                const hiIdx = filtered.findIndex(w => w.id === highlightedCatalogWineId);
                if (hiIdx >= 0) {
                    catalogCurrentPage = Math.floor(hiIdx / catalogPageSize) + 1;
                }
            }
            if (catalogCurrentPage > totalPages) catalogCurrentPage = totalPages;
            if (catalogCurrentPage < 1) catalogCurrentPage = 1;

            const startIdx = (catalogCurrentPage - 1) * catalogPageSize;
            const endIdx = Math.min(filtered.length, startIdx + catalogPageSize);
            const pageItems = filtered.slice(startIdx, endIdx);

            grid.className = "block";
            grid.innerHTML = renderCatalogItemsCollection(pageItems);
            bindCatalogCardActions(grid);
            renderCatalogPaginationBar(filtered.length, totalPages, startIdx, endIdx);
        }

        /* --- Atlas Cartográfico de Terroirs & Bodegas D.O. (Tab 1) --- */

        function populateAtlasDishSelect() {
            const select = document.getElementById("atlas-radar-dish-select");
            if (!select || allDishes.length === 0) return;
            select.innerHTML = allDishes.map(d =>
                `<option value="${escapeHtml(d.id)}" ${d.id === selectedDishId ? 'selected' : ''}>${escapeHtml(d.name)} (${escapeHtml(d.category)})</option>`
            ).join("");
        }

        function fitAtlasToCurrentScope(animate = true) {
            if (!leafletMap) return;
            const targetBounds = (selectedCountry && COUNTRY_BOUNDS[selectedCountry])
                ? COUNTRY_BOUNDS[selectedCountry]
                : COUNTRY_BOUNDS[""];
            if (animate) {
                leafletMap.flyToBounds(targetBounds, { padding: [24, 24], duration: 0.75 });
            } else {
                leafletMap.fitBounds(targetBounds, { padding: [24, 24], animate: false });
            }
        }

        async function initAtlas() {
            await loadAtlasLayer(activeAtlasLayer);
        }

        async function filterAtlasByCountry(country, activeBtn) {
            selectedCountry = country;
            selectedDo = "";
            document.querySelectorAll("#country-pills-bar .country-pill").forEach(b => b.classList.remove("is-active"));
            if (activeBtn) activeBtn.classList.add("is-active");

            const labelEl = document.getElementById("atlas-selected-country-label");
            if (labelEl) {
                const totalCountries = new Set(allRegions.map(r => r.country).filter(Boolean)).size || 4;
                labelEl.textContent = country ? `${country} · Atlas Regional` : `Europa (${totalCountries} Países)`;
            }

            await loadAtlasLayer(activeAtlasLayer);
            fitAtlasToCurrentScope(true);
        }

        async function filterAtlasByWineType(wineType, activeBtn) {
            selectedAtlasWineType = wineType;
            selectedDo = "";
            document.querySelectorAll("#atlas-wine-type-pills-bar .atlas-type-pill").forEach(b => b.classList.remove("is-active"));
            if (activeBtn) activeBtn.classList.add("is-active");

            const labelEl = document.getElementById("atlas-selected-type-label");
            if (labelEl) {
                labelEl.textContent = wineType ? translateWineType(wineType) : "Todos los tipos";
            }

            await loadAtlasLayer(activeAtlasLayer);
            fitAtlasToCurrentScope(true);
        }

        async function loadAtlasLayer(layer) {
            try {
                const params = new URLSearchParams({ layer });
                if (selectedCountry) params.set("country", selectedCountry);
                if (selectedAtlasWineType) params.set("wine_type", selectedAtlasWineType);
                const res = await fetch(`/api/v1/atlas/geojson?${params.toString()}`);
                if (!res.ok) throw new Error("Fallo al obtener GeoJSON del Atlas.");
                const data = await res.json();
                atlasFeatures = data.features || [];

                const badge = document.getElementById("atlas-status-badge");
                const uniqueDos = new Set(atlasFeatures.map(f => f.properties.appellation)).size;
                if (badge) {
                    const wineriesCount = atlasFeatures.filter(f => f.properties.feature_type === "winery").length;
                    const regionsCount = atlasFeatures.filter(f => f.properties.feature_type === "region").length;
                    if (layer === "regions") badge.textContent = `${regionsCount} Regiones`;
                    else if (layer === "all") badge.textContent = `${regionsCount} Regiones · ${wineriesCount} Bodegas`;
                    else badge.textContent = `${uniqueDos} Regiones · ${wineriesCount} Bodegas`;
                }

                const doLabelEl = document.getElementById("atlas-selected-do-label");
                if (doLabelEl && !selectedDo) {
                    doLabelEl.textContent = `Todas las regiones (${uniqueDos} D.O.)`;
                }

                populateDoPills();

                if (atlasFeatures.length > 0) {
                    const matchingDo = selectedDo ? atlasFeatures.find(f => f.properties.appellation === selectedDo) : null;
                    selectAtlasFeature(matchingDo || atlasFeatures[0]);
                } else {
                    activeAtlasFeature = null;
                    const listEl = document.getElementById("terroir-wineries-list");
                    if (listEl) {
                        listEl.innerHTML = `<p class="text-xs italic text-walnut py-2">No hay bodegas catalogadas para esta combinación de país y tipo de vino.</p>`;
                    }
                    const countEl = document.getElementById("terroir-winery-count");
                    if (countEl) countEl.textContent = "0 bodegas";
                }

                if (activeBasemapId !== "svg-offline" && typeof L !== "undefined" && typeof L.map === "function") {
                    initLeafletAtlas();
                } else {
                    initSvgFallbackAtlas();
                }
            } catch (err) {
                console.warn("Leaflet offline o error GeoJSON, activando fallback SVG:", err);
                initSvgFallbackAtlas();
            }
        }

        function populateDoPills() {
            const container = document.getElementById("do-pills-bar");
            if (!container) return;
            const dos = [...new Set(atlasFeatures.map(f => f.properties.appellation))].sort();

            container.innerHTML = `<button type="button" data-do="" class="do-pill px-3 py-1.5 rounded-sm ${selectedDo === "" ? "is-active" : ""} cursor-pointer">Todas (${dos.length} D.O.)</button>`;

            dos.forEach(doName => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.setAttribute("data-do", doName);
                btn.className = `do-pill px-3 py-1.5 rounded-sm cursor-pointer ${selectedDo === doName ? "is-active" : ""}`;
                btn.textContent = doName.replace("D.O.Ca. ", "").replace("D.O.Q. ", "").replace("D.O. ", "");
                btn.addEventListener("click", () => filterAtlasByDo(doName, btn));
                container.appendChild(btn);
            });

            const allBtn = container.querySelector('button[data-do=""]');
            if (allBtn) {
                allBtn.addEventListener("click", () => filterAtlasByDo("", allBtn));
            }
        }

        function filterAtlasByDo(doName, activeBtn) {
            selectedDo = doName;
            document.querySelectorAll("#do-pills-bar .do-pill").forEach(b => b.classList.remove("is-active"));
            if (activeBtn) activeBtn.classList.add("is-active");

            const uniqueDos = new Set(atlasFeatures.map(f => f.properties.appellation)).size;
            document.getElementById("atlas-selected-do-label").textContent = doName || `Todas las regiones (${uniqueDos} D.O.)`;

            const matching = doName ? atlasFeatures.filter(f => f.properties.appellation === doName) : atlasFeatures;
            if (matching.length > 0) {
                selectAtlasFeature(matching[0]);
            }

            if (leafletMap) {
                if (doName && matching.length > 0) {
                    const first = matching[0];
                    leafletMap.setView([first.geometry.coordinates[1], first.geometry.coordinates[0]], 8, { animate: true });
                } else {
                    fitAtlasToCurrentScope(true);
                }
            }

            highlightSvgMarkers(doName);
        }

        function resolveSensoryForAtlasFeature(feature) {
            const p = feature.properties;
            if (p.sensory) return { sensory: p.sensory, wine: p };
            const doWines = allWines.filter(
                w => w.appellation === p.appellation && (!selectedAtlasWineType || w.wine_type === selectedAtlasWineType)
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

        function computeClientCompatibility(a, b) {
            const sq = (a.body - b.body) ** 2 + (a.acidity - b.acidity) ** 2 + (a.tannins - b.tannins) ** 2 + (a.fruit - b.fruit) ** 2 + (a.oak - b.oak) ** 2;
            const maxDist = Math.sqrt(5 * 81);
            return Math.max(0, Math.min(100, 100 * (1 - Math.sqrt(sq) / maxDist)));
        }

        function updateAtlasRadar(feature) {
            const resolved = resolveSensoryForAtlasFeature(feature);
            const wineSensory = resolved.sensory;
            const info = resolved.wine;

            const dishSelect = document.getElementById("atlas-radar-dish-select");
            const refDishId = (dishSelect && dishSelect.value) ? dishSelect.value : selectedDishId;
            const dish = allDishes.find(d => d.id === refDishId) || { name: "Plato de referencia", target_sensory: { body: 7, acidity: 7, tannins: 7, fruit: 7, oak: 7 } };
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
                if (radarChart) radarChart.destroy();
                radarChart = new Chart(ctx, buildRadarConfig(target, wineSensory, info.name, dish.name));
            }
        }

        function selectAtlasFeature(feature) {
            activeAtlasFeature = feature;
            const p = feature.properties;

            document.getElementById("terroir-community").textContent = p.autonomous_community || "España";
            document.getElementById("terroir-altitude").textContent = p.altitude_range_m ? `${p.altitude_range_m}` : `${p.altitude_m || 500} m altitud`;
            document.getElementById("terroir-do-name").textContent = p.appellation;
            document.getElementById("terroir-tagline").textContent = p.tagline || p.description || p.winery_catalog_summary || "";
            document.getElementById("terroir-climate").textContent = p.climate;
            document.getElementById("terroir-soil").textContent = p.soil;
            document.getElementById("terroir-grape").textContent = p.signature_grape;

            const isRegion = p.feature_type === "region";
            const doWines = allWines.filter(
                w => w.appellation === p.appellation && (!selectedAtlasWineType || w.wine_type === selectedAtlasWineType)
            );
            document.getElementById("terroir-winery").textContent = isRegion ? `${p.winery_count || doWines.length} bodegas en D.O.` : p.winery;
            document.getElementById("terroir-wine-name").textContent = isRegion ? (doWines[0] ? `${doWines[0].name} (${doWines[0].vintage})` : p.name) : `${p.name} (${p.vintage})`;

            const listEl = document.getElementById("terroir-wineries-list");
            const sameDoWineries = doWines.length > 0 ? doWines : atlasFeatures.filter(f => f.properties.appellation === p.appellation && f.properties.feature_type === "winery").map(f => f.properties);
            document.getElementById("terroir-winery-count").textContent = `${sameDoWineries.length} bodegas`;

            listEl.innerHTML = sameDoWineries.map(w => {
                const isCur = !isRegion && w.id === feature.id;
                return `
                    <button type="button" data-wine-id="${escapeHtml(w.id)}" class="w-full text-left p-2 rounded flex items-center justify-between gap-2 text-xs transition cursor-pointer ${isCur ? 'bg-bordeaux text-cream font-medium' : 'bg-cream hover:bg-butter text-espresso'}">
                        <span class="truncate">${escapeHtml(w.winery)} · ${escapeHtml(w.name)}</span>
                        <span class="font-mono text-[11px] shrink-0">${(w.price_eur || 0).toFixed(2)} €</span>
                    </button>
                `;
            }).join("");

            listEl.querySelectorAll("button").forEach(btn => {
                btn.addEventListener("click", () => {
                    const wid = btn.getAttribute("data-wine-id");
                    const foundFeature = atlasFeatures.find(f => f.id === wid);
                    if (foundFeature) {
                        selectAtlasFeature(foundFeature);
                        if (leafletMap) {
                            leafletMap.setView([foundFeature.geometry.coordinates[1], foundFeature.geometry.coordinates[0]], 8, { animate: true });
                        }
                    } else {
                        const foundWine = allWines.find(w => w.id === wid);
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

        function syncBasemapButtons(providerId) {
            document.querySelectorAll(".atlas-basemap-btn").forEach(btn => {
                const isActive = btn.getAttribute("data-basemap") === providerId;
                btn.classList.toggle("is-active", isActive);
                btn.classList.toggle("text-walnut", !isActive);
            });
        }

        function toggleAtlasSvgVisibility(showSvg) {
            const mapDiv = document.getElementById("atlas-map");
            const fallbackDiv = document.getElementById("atlas-svg-fallback");
            if (mapDiv) mapDiv.classList.toggle("hidden", showSvg);
            if (fallbackDiv) {
                fallbackDiv.classList.toggle("hidden", !showSvg);
                fallbackDiv.classList.toggle("flex", showSvg);
            }
        }

        function switchBasemapProvider(providerId) {
            if (providerId === "svg-offline") {
                initSvgFallbackAtlas();
                return;
            }
            if (typeof L === "undefined" || typeof L.map !== "function") {
                initSvgFallbackAtlas();
                showToast("Leaflet.js no disponible sin conexión; manteniendo Atlas SVG.", { variant: "warning" });
                return;
            }
            activeBasemapId = BASEMAP_PROVIDERS[providerId] ? providerId : "osm-editorial";
            initLeafletAtlas();
            setTimeout(() => {
                if (atlasMap) {
                    atlasMap.invalidateSize();
                    if (!selectedDo) fitAtlasToCurrentScope(false);
                }
            }, 60);
        }

        function applyLeafletBasemap(providerId) {
            if (!leafletMap) return;
            const resolvedId = BASEMAP_PROVIDERS[providerId] ? providerId : "osm-editorial";
            const cfg = BASEMAP_PROVIDERS[resolvedId];
            activeBasemapId = resolvedId;
            syncBasemapButtons(resolvedId);
            toggleAtlasSvgVisibility(false);

            if (activeTileLayer) {
                leafletMap.removeLayer(activeTileLayer);
                activeTileLayer = null;
            }
            consecutiveTileErrors = 0;

            const tileLayer = L.tileLayer(cfg.url, cfg.options);
            tileLayer.on("tileload", () => {
                consecutiveTileErrors = 0;
            });
            tileLayer.on("tileerror", () => {
                if (activeTileLayer !== tileLayer) return;
                consecutiveTileErrors += 1;
                if (consecutiveTileErrors >= MAX_CONSECUTIVE_TILE_ERRORS) {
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

            activeTileLayer = tileLayer.addTo(leafletMap);
        }

        function initLeafletAtlas() {
            try {
                if (activeBasemapId === "svg-offline") {
                    initSvgFallbackAtlas();
                    return;
                }
                const mapEl = document.getElementById("atlas-map");
                if (!mapEl) return;
                toggleAtlasSvgVisibility(false);

                if (!leafletMap) {
                    leafletMap = L.map("atlas-map", {
                        center: EUROPE_DEFAULT_VIEW.center,
                        zoom: EUROPE_DEFAULT_VIEW.zoom,
                        zoomSnap: 0.25,
                        zoomDelta: 0.5,
                        zoomControl: true,
                        attributionControl: true
                    });
                    if (leafletMap.attributionControl) {
                        leafletMap.attributionControl.setPrefix(false);
                    }
                    atlasMap = leafletMap;
                    fitAtlasToCurrentScope(false);
                }

                applyLeafletBasemap(activeBasemapId);

                if (activeTab !== "atlas") {
                    atlasNeedsInitialCenter = true;
                }

                mapMarkers.forEach(m => leafletMap.removeLayer(m.marker));
                mapMarkers = [];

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

                atlasFeatures.forEach(feat => {
                    const coords = feat.geometry.coordinates;
                    const isRegion = feat.properties.feature_type === "region";
                    const marker = L.marker([coords[1], coords[0]], { icon: isRegion ? regionIcon : wineryIcon }).addTo(leafletMap);
                    const tooltipHtml = isRegion
                        ? `<strong>${escapeHtml(feat.properties.appellation)}</strong><br><span style="font-size:11px;color:#6A5A4F">${feat.properties.winery_count || 3} bodegas · ${escapeHtml(feat.properties.autonomous_community)}</span>`
                        : `<strong>${escapeHtml(feat.properties.winery)}</strong><br><span style="font-size:11px;color:#6A5A4F">${escapeHtml(feat.properties.appellation)} · ${escapeHtml(feat.properties.name)}</span>`;
                    marker.bindTooltip(tooltipHtml, { direction: "top", offset: [0, -8] });
                    marker.on("click", () => selectAtlasFeature(feat));
                    mapMarkers.push({ marker, feature: feat });
                });
            } catch (err) {
                console.error("Leaflet init error, switching to SVG fallback:", err);
                initSvgFallbackAtlas();
            }
        }

        const EUROPE_SVG_POLYGONS = [
            { country: "Inglaterra", label: "INGLATERRA", labelPos: [-1.4, 52.0], points: [[-5.5, 50.1], [-4.2, 50.3], [-2.0, 50.6], [-0.2, 50.8], [1.4, 51.1], [1.7, 52.5], [0.3, 53.0], [-0.1, 54.0], [-1.6, 55.6], [-3.2, 55.0], [-3.1, 53.4], [-4.8, 52.8], [-5.2, 51.7], [-3.3, 51.4], [-4.6, 51.1], [-5.5, 50.1]] },
            { country: "España", label: "ESPAÑA", labelPos: [-4.0, 40.1], points: [[-9.3, 43.0], [-7.5, 43.7], [-4.5, 43.5], [-1.8, 43.4], [0.5, 42.8], [3.3, 42.4], [2.2, 41.3], [0.7, 40.7], [-0.4, 39.4], [0.2, 38.7], [-1.0, 37.6], [-3.0, 36.7], [-5.6, 36.0], [-6.4, 36.6], [-7.5, 37.2], [-9.0, 37.0], [-9.4, 38.7], [-8.9, 41.2], [-8.8, 42.4], [-9.3, 43.0]] },
            { country: "Francia", label: "FRANCIA", labelPos: [2.3, 46.7], points: [[-4.8, 48.4], [-2.0, 48.7], [-1.8, 49.7], [0.1, 49.5], [1.8, 51.0], [4.2, 50.0], [6.2, 49.5], [8.2, 49.0], [7.6, 47.6], [6.9, 46.2], [6.8, 44.8], [7.5, 43.8], [6.2, 43.1], [4.8, 43.4], [3.1, 43.2], [3.2, 42.4], [0.5, 42.8], [-1.8, 43.4], [-1.3, 44.6], [-1.1, 46.1], [-2.3, 47.3], [-4.8, 48.4]] },
            { country: "Francia", label: "", labelPos: null, points: [[8.7, 42.6], [9.5, 43.0], [9.5, 41.4], [8.6, 42.0], [8.7, 42.6]] },
            { country: "Italia", label: "ITALIA", labelPos: [12.5, 43.2], points: [[6.7, 45.1], [7.6, 46.0], [9.5, 46.3], [11.5, 47.0], [13.7, 46.5], [13.9, 45.6], [12.3, 45.4], [12.6, 44.0], [13.8, 43.3], [14.9, 42.1], [16.1, 41.9], [16.1, 41.2], [18.4, 40.1], [18.3, 39.8], [16.8, 40.3], [16.5, 39.5], [17.1, 38.9], [16.2, 38.0], [15.6, 38.1], [15.8, 39.2], [15.1, 40.2], [14.1, 40.8], [12.5, 41.6], [11.1, 42.4], [10.3, 43.7], [9.6, 44.1], [8.9, 44.4], [7.5, 43.8], [6.7, 45.1]] },
            { country: "Italia", label: "", labelPos: null, points: [[12.4, 37.9], [13.8, 38.1], [15.6, 38.2], [15.1, 36.7], [13.6, 37.1], [12.5, 37.6], [12.4, 37.9]] },
            { country: "Italia", label: "", labelPos: null, points: [[8.2, 40.9], [9.4, 41.2], [9.8, 40.4], [9.5, 39.1], [8.4, 39.1], [8.2, 40.9]] }
        ];

        function buildSvgAtlasFeaturesFallback() {
            const matchesCountry = (c) => !selectedCountry || c === selectedCountry;
            const matchesType = (t) => !selectedAtlasWineType || t === selectedAtlasWineType;
            const wineFeats = allWines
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
            const regionFeats = allRegions
                .filter(r => matchesCountry(r.country) && (!selectedAtlasWineType || activeDos.has(r.appellation)) && Array.isArray(r.coordinates) && r.coordinates.length === 2)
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
            if (activeAtlasLayer === "regions") return regionFeats;
            if (activeAtlasLayer === "all") return [...regionFeats, ...wineFeats];
            return wineFeats;
        }

        function initSvgFallbackAtlas() {
            activeBasemapId = "svg-offline";
            syncBasemapButtons("svg-offline");
            toggleAtlasSvgVisibility(true);
            const canvas = document.getElementById("svg-map-canvas");
            if (!canvas) return;

            const featuresToPlot = atlasFeatures.length > 0 ? atlasFeatures : buildSvgAtlasFeaturesFallback();
            const svgW = 760;
            const svgH = 420;
            const padX = 36;
            const padY = 26;

            let latMin = 35.2;
            let latMax = 53.2;
            let lonMin = -10.2;
            let lonMax = 19.2;
            if (selectedCountry && COUNTRY_BOUNDS[selectedCountry]) {
                const b = COUNTRY_BOUNDS[selectedCountry];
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

            // Graticule lines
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

            // European landmass outlines
            EUROPE_SVG_POLYGONS.forEach(poly => {
                const isSelectedCountry = !selectedCountry || poly.country === selectedCountry;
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

            // Background region halos when showing wineries layer so both regions & wineries appear
            if (activeAtlasLayer === "wineries" && allRegions.length > 0) {
                const plottedDos = new Set(featuresToPlot.map(f => f.properties.appellation));
                allRegions.forEach(reg => {
                    if (selectedCountry && reg.country !== selectedCountry) return;
                    if (selectedAtlasWineType && !plottedDos.has(reg.appellation)) return;
                    if (!Array.isArray(reg.coordinates) || reg.coordinates.length < 2) return;
                    const rx = lonToX(reg.coordinates[0]).toFixed(1);
                    const ry = latToY(reg.coordinates[1]).toFixed(1);
                    const isDoActive = !selectedDo || selectedDo === reg.appellation;
                    svgContent += `
                        <g class="svg-region-halo cursor-pointer" data-do="${escapeHtml(reg.appellation)}" transform="translate(${rx}, ${ry})" opacity="${isDoActive ? '0.9' : '0.3'}">
                            <circle r="11" fill="rgba(156, 111, 56, 0.14)" stroke="rgba(156, 111, 56, 0.55)" stroke-width="1" stroke-dasharray="2 2" />
                            <title>${escapeHtml(reg.appellation)} (${escapeHtml(reg.country)} · ${reg.wine_count} vinos)</title>
                        </g>
                    `;
                });
            }

            // Plot regions and wineries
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
                const isActive = activeAtlasFeature && activeAtlasFeature.id === feat.id;
                const r = isRegion ? 8 : (isActive ? 6.5 : 4.5);
                const fill = isRegion ? "#9C6F38" : "#6B1D28";
                const stroke = isActive ? "#231B16" : "#FAF6EE";
                const strokeW = isActive ? "2" : "1.2";
                const opacity = (!selectedDo || feat.properties.appellation === selectedDo) ? "1.0" : "0.28";
                svgContent += `
                    <g class="svg-pin cursor-pointer" data-feat-id="${escapeHtml(feat.id)}" data-do="${escapeHtml(feat.properties.appellation)}" transform="translate(${x}, ${y})" opacity="${opacity}">
                        <circle r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeW}" />
                        <circle r="${isRegion ? 2.4 : 1.6}" fill="#FAF6EE" />
                        <title>${escapeHtml(feat.properties.winery || feat.properties.name)} (${escapeHtml(feat.properties.appellation)} · ${escapeHtml(feat.properties.country || "")})</title>
                    </g>
                `;
            });

            // Legend inside SVG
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
                        highlightSvgMarkers(selectedDo);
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

        function highlightSvgMarkers(doName) {
            const canvas = document.getElementById("svg-map-canvas");
            if (!canvas) return;
            canvas.querySelectorAll(".svg-pin").forEach(pin => {
                const pinDo = pin.getAttribute("data-do");
                const fid = pin.getAttribute("data-feat-id");
                const isSelectedFeat = activeAtlasFeature && activeAtlasFeature.id === fid;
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

        /* --- Contextual Cross-Tab Bridges --- */

        function bridgeAtlasToCarte(feature) {
            const p = feature.properties;
            catalogCountryFilter = "";
            catalogDoFilter = p.appellation || "";
            catalogSearchQuery = "";
            catalogTypeFilter = selectedAtlasWineType || "";
            catalogPriceFilter = "";
            catalogCurrentPage = 1;
            highlightedCatalogWineId = p.feature_type === "winery" ? p.id : "";

            const countrySelect = document.getElementById("catalog-country-filter");
            const doSelect = document.getElementById("catalog-do-filter");
            const searchInput = document.getElementById("catalog-search-input");
            const priceSelect = document.getElementById("catalog-price-filter");
            if (countrySelect) countrySelect.value = "";
            populateCatalogFilters();
            if (doSelect) doSelect.value = catalogDoFilter;
            if (searchInput) searchInput.value = "";
            if (priceSelect) priceSelect.value = "";

            renderWineCatalog();
            switchTab("carte", true);

            setTimeout(() => {
                const targetEl = highlightedCatalogWineId
                    ? Array.from(document.querySelectorAll("[data-catalog-wine-id]"))
                        .find(el => el.getAttribute("data-catalog-wine-id") === highlightedCatalogWineId)
                    : document.getElementById("catalog-section");
                if (targetEl) targetEl.scrollIntoView({ behavior: "smooth", block: "center" });
            }, 120);

            showToast(`Filtrando La Carte por ${p.appellation}`);
        }

        function bridgeAtlasToBodega(feature) {
            const p = feature.properties;
            let wineId = p.feature_type === "winery" ? p.id : "";
            if (!wineId) {
                const firstInDo = allWines.find(w => w.appellation === p.appellation);
                wineId = firstInDo ? firstInDo.id : (allWines[0] ? allWines[0].id : "");
            }
            const wine = allWines.find(w => w.id === wineId);
            const sel = document.getElementById("cellar-wine-select");
            const priceInput = document.getElementById("cellar-price-input");
            if (sel && wineId) {
                sel.value = wineId;
            }
            if (priceInput && wine) {
                priceInput.value = wine.price_eur.toFixed(2);
            }

            switchTab("bodega", true);
            setTimeout(() => {
                document.getElementById("cellar-qty-input")?.focus();
            }, 100);

            showToast(`${wine ? wine.name : p.name} preseleccionado en Mi Bodega`);
        }

        function bridgeWineToAtlas(wineId) {
            const wine = allWines.find(w => w.id === wineId);
            if (!wine) return;

            selectedDo = wine.appellation;
            switchTab("atlas", true);

            const doBtn = Array.from(document.querySelectorAll("#do-pills-bar .do-pill"))
                .find(b => b.getAttribute("data-do") === wine.appellation);
            document.querySelectorAll("#do-pills-bar .do-pill").forEach(b => b.classList.remove("is-active"));
            if (doBtn) doBtn.classList.add("is-active");
            document.getElementById("atlas-selected-do-label").textContent = wine.appellation;

            const feat = atlasFeatures.find(f => f.id === wine.id) || {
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
            if (activeBasemapId === "svg-offline") {
                initSvgFallbackAtlas();
            }
            setTimeout(() => {
                if (atlasMap) {
                    atlasMap.invalidateSize();
                    atlasMap.setView([wine.latitude, wine.longitude], 8, { animate: true });
                }
            }, 90);
            showToast(`Mostrando ${wine.winery} en el Atlas de Terroirs`);
        }

        const PLANNER_COURSE_TYPES = [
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

        function getPlannerBottleGroups() {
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

        function buildCourseGroupsPayload() {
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
            if (spec && allDishes.some(d => d.id === spec.defaultDish)) return spec.defaultDish;
            const preferredSet = new Set(spec ? spec.categories : []);
            const match = allDishes.find(d => preferredSet.has(getCategoryForDish(d)));
            return match ? match.id : (allDishes[0]?.id || "chuleton-brasa");
        }

        function syncPlannerBudgetControls() {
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
                const minSuggested = bottleCount * 20;
                if (parseFloat(slider.value) < minSuggested) {
                    const bumped = Math.min(500, Math.ceil(minSuggested / 5) * 5);
                    slider.value = bumped;
                    valLabel.textContent = `${bumped} €`;
                }
            }
        }

        function buildDishOptionsForCourseType(courseType, selectedId) {
            const spec = PLANNER_COURSE_TYPES.find(t => t.value === courseType);
            const preferredSet = new Set(spec ? spec.categories : []);
            const preferred = allDishes.filter(d => preferredSet.has(getCategoryForDish(d)));
            const others = allDishes.filter(d => !preferredSet.has(getCategoryForDish(d)));
            const optHtml = (list) => list.map(d =>
                `<option value="${escapeHtml(d.id)}" ${d.id === selectedId ? "selected" : ""}>${escapeHtml(d.name)} (${escapeHtml(d.category)})</option>`
            ).join("");
            return `<optgroup label="Recomendados para ${escapeHtml(courseType)}">${optHtml(preferred)}</optgroup>` +
                `<optgroup label="Toda La Carte">${optHtml(others)}</optgroup>`;
        }

        function renderPlannerCourses() {
            const container = document.getElementById("plan-courses-builder");
            if (!container || allDishes.length === 0) return;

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
        }

        function addPlannerCourse() {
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

        function removePlannerCourse(idx) {
            if (plannerCourses.length <= 3) return;
            plannerCourses.splice(idx, 1);
            if (plannerCourses[0]) plannerCourses[0].shareWithPrev = false;
            renderPlannerCourses();
            generateMenuPlan();
        }

        function bridgePairingToVeladas() {
            const dish = allDishes.find(d => d.id === selectedDishId);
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

            switchTab("veladas", true);
            generateMenuPlan();
            showToast(`Velada adaptada con "${dish.name}" (${smartTotalBudget} € total)`);
        }

        /* --- Evening & Flexible 3-to-7 Course Menu Sommelier Planner (Tab 3) --- */

        function populatePlannerSelects() {
            if (allDishes.length === 0) return;
            plannerCourses = plannerCourses.map((c, idx) => ({
                course_type: c.course_type,
                dish_id: allDishes.some(d => d.id === c.dish_id) ? c.dish_id : getDefaultDishForCourseType(c.course_type),
                shareWithPrev: idx > 0 ? Boolean(c.shareWithPrev) : false
            }));
            renderPlannerCourses();
        }

        let lastGeneratedMenuPlan = null;

        async function generateMenuPlan() {
            const budget = parseFloat(document.getElementById("plan-budget-slider")?.value || "110");
            const coursesPayload = plannerCourses.map(c => ({
                course_type: c.course_type,
                dish_id: c.dish_id
            }));
            const courseGroupsPayload = buildCourseGroupsPayload();

            const payload = {
                occasion: selectedOccasion,
                courses: coursesPayload,
                total_budget_eur: budget
            };
            if (courseGroupsPayload) {
                payload.course_groups = courseGroupsPayload;
            }

            try {
                const res = await fetch("/api/v1/pairings/menu-plan", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                if (res.ok) {
                    const data = await res.json();
                    lastGeneratedMenuPlan = data;
                    renderMenuPlanResults(data);
                    return;
                }
            } catch (err) {
                console.warn("Endpoint /api/v1/pairings/menu-plan no disponible:", err);
            }

            const fallbackData = buildLocalMenuPlan(selectedOccasion, coursesPayload);
            lastGeneratedMenuPlan = fallbackData;
            renderMenuPlanResults(fallbackData);
        }

        function buildLocalMenuPlan(occasion, coursesPayload) {
            const defaultWines = [
                { id: "gramona-imperial", name: "Gramona Imperial Brut Nature", winery: "Gramona", appellation: "Corpinnat", vintage: 2017, price_eur: 24.50, tagline: "Burbuja cremosa y acidez gastronómica.", sensory: { body: 5.5, acidity: 8.5, tannins: 1.5, fruit: 7.0, oak: 4.5 }, vintage_label: "En su cumbre hoy", vintage_color: "green", fridge: "2 horas en nevera (8 °C)", uncork: "Descorche directo", note: "Acidez viva que limpia el paladar." },
                { id: "vina-ardanza-reserva", name: "Viña Ardanza Reserva", winery: "La Rioja Alta, S.A.", appellation: "D.O.Ca. Rioja", vintage: 2017, price_eur: 34.00, tagline: "Elegancia clásica riojana de taninos sedosos.", sensory: { body: 7.5, acidity: 7.0, tannins: 7.5, fruit: 7.5, oak: 8.0 }, vintage_label: "Plenitud de guarda", vintage_color: "gold", fridge: "20 min en nevera (16 °C)", uncork: "Decantar 30 min", note: "Nervio tánico elegante para el plato principal." },
                { id: "la-panesa-fino", name: "Fino La Panesa Especial", winery: "Emilio Hidalgo", appellation: "D.O. Jerez-Xérès-Sherry", vintage: 2018, price_eur: 32.00, tagline: "Salinidad y almendra verde en bota.", sensory: { body: 6.5, acidity: 7.5, tannins: 2.0, fruit: 4.5, oak: 8.5 }, vintage_label: "Solera viva", vintage_color: "gold", fridge: "40 min en nevera (12 °C)", uncork: "Copa amplia", note: "Salinidad noble para quesos curados y cierre." }
            ];

            const builtCourses = (coursesPayload || []).map((c, idx) => {
                const dish = allDishes.find(d => d.id === c.dish_id) || { name: "Plato seleccionado", description: "" };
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

        function wrapChartLabel(text, maxLineChars = 22) {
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

        function formatProgressionCourseLabel(entry, idx) {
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

        function renderProgressionChart(entries, isValid) {
            const badge = document.getElementById("plan-progression-badge");
            if (badge) {
                badge.textContent = isValid !== false ? "Progresión Ascendente Óptima" : "Progresión de Contraste";
            }
            const canvas = document.getElementById("progressionChart");
            if (!canvas || typeof Chart === "undefined" || !entries || entries.length === 0) return;

            const labels = entries.map((c, idx) => formatProgressionCourseLabel(c, idx));
            const extract = (key) => entries.map(c => (c.wine && c.wine.sensory) ? c.wine.sensory[key] : 5.0);

            if (progressionChart) progressionChart.destroy();
            progressionChart = new Chart(canvas.getContext("2d"), {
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

        let printFitOnePage = false;
        let printIncludeCurve = true;

        function recalculatePrintOnePageScale() {
            const card = document.getElementById("printable-menu-card");
            const badge = document.getElementById("print-fit-status-badge");
            if (!card) return 1;

            if (!printFitOnePage) {
                card.style.removeProperty("--print-fit-scale");
                if (badge) {
                    badge.textContent = "A4 · Flujo natural";
                    badge.className = "text-[10px] font-mono px-2.5 py-1 rounded bg-cream border border-espresso/15 text-walnut tabular-nums";
                }
                return 1;
            }

            // Conservative printable A4 height budget (297mm - 20mm margins, plus browser header/footer headroom)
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

        function syncPrintLayoutOptions() {
            const card = document.getElementById("printable-menu-card");
            const dynamicPageStyle = document.getElementById("dynamic-print-page-style");
            document.body.classList.toggle("print-fit-one-page-mode", printFitOnePage);
            if (card) {
                card.classList.toggle("print-fit-one-page", printFitOnePage);
                card.classList.toggle("print-hide-curve", !printIncludeCurve);
            }
            if (dynamicPageStyle) {
                dynamicPageStyle.textContent = printFitOnePage
                    ? "@page { size: A4 portrait; margin: 10mm 12mm; }"
                    : "@page { size: A4 portrait; margin: 14mm 16mm; }";
            }
            return recalculatePrintOnePageScale();
        }

        function printMenuCard() {
            syncPrintLayoutOptions();
            window.print();
        }

        function renderPrintableProgressionSvg(entries, isValid) {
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

        function renderMenuPlanResults(data) {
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
                    <div class="bg-cream border ${isMulti ? "border-bordeaux/35" : "border-espresso/15"} rounded p-5 space-y-4 flex flex-col justify-between shadow-2xs">
                        <div class="space-y-3">
                            <div class="flex items-center justify-between gap-2 border-b border-espresso/10 pb-2">
                                <span class="text-xs font-mono text-bordeaux uppercase tracking-wider font-semibold">${escapeHtml(grp.group_label)}</span>
                                <span class="text-[10px] font-mono px-2 py-0.5 rounded border ${badgeColorClass} font-medium">
                                    ${escapeHtml(vintageLabel)}
                                </span>
                            </div>
                            <div class="space-y-1.5">
                                ${dishesHtml}
                            </div>
                            <div class="pt-2 border-t border-espresso/8 space-y-1">
                                <div class="flex justify-between items-baseline gap-2">
                                    <span class="font-serif text-lg text-bordeaux font-medium">${escapeHtml(wine.name || '')}</span>
                                    <span class="font-mono text-xs text-espresso font-semibold tabular-nums shrink-0">${(wine.price_eur || 0).toFixed(2)} €</span>
                                </div>
                                <div class="text-xs font-mono text-walnut">
                                    ${escapeHtml(wine.winery || '')} · ${escapeHtml(wine.appellation || '')} (${escapeHtml(wine.vintage || '')})
                                </div>
                                <p class="text-xs font-serif italic text-walnut/90 line-clamp-2 mt-1">«${escapeHtml(wine.tagline || wine.tasting_notes || '')}»</p>
                            </div>
                        </div>

                        <div class="space-y-2.5 pt-3 border-t border-espresso/10 text-xs">
                            <div class="bg-butter/60 rounded p-2.5 space-y-1.5 font-sans">
                                <div class="text-[11px] text-espresso/90 flex items-start gap-1.5">
                                    <span class="shrink-0">❄️</span>
                                    <span><strong>Nevera:</strong> ${escapeHtml(grp.fridge_tip || 'Temperatura recomendada')}</span>
                                </div>
                                <div class="text-[11px] text-espresso/90 flex items-start gap-1.5">
                                    <span class="shrink-0">🍾</span>
                                    <span><strong>Descorche:</strong> ${escapeHtml(grp.uncork_tip || 'Servicio directo')}</span>
                                </div>
                            </div>
                            <div class="flex items-center justify-between gap-2 pt-1">
                                <p class="text-[11px] text-walnut italic leading-relaxed line-clamp-2">${escapeHtml(grp.sommelier_note || '')}</p>
                                ${wine.id ? `<button type="button" data-course-wine-id="${escapeHtml(wine.id)}" class="btn-course-add-cellar shrink-0 px-2 py-1 text-[10px] font-mono rounded border border-bordeaux/30 text-bordeaux hover:bg-bordeaux hover:text-cream transition cursor-pointer">+ Bodega</button>` : ''}
                            </div>
                        </div>
                    </div>
                `;
            }).join("");

            coursesGrid.querySelectorAll(".btn-course-add-cellar").forEach(btn => {
                btn.addEventListener("click", () => {
                    quickAddWineToCellar(btn.getAttribute("data-course-wine-id"), "Velada");
                });
            });

            const printList = document.getElementById("print-courses-list");
            document.getElementById("print-card-title").textContent = data.printable_card_title || data.occasion || selectedOccasion;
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
                            <span class="text-walnut">${escapeHtml(wine.appellation || '')} · Añada ${escapeHtml(wine.vintage || '')}</span>
                        </div>
                        <div class="grid grid-cols-1 sm:grid-cols-12 gap-3 items-baseline">
                            <div class="sm:col-span-7 space-y-1.5">
                                ${dishesBlock}
                            </div>
                            <div class="sm:col-span-5 sm:text-right space-y-0.5">
                                <span class="print-course-wine-name font-serif text-xl text-bordeaux font-normal block">${escapeHtml(wine.name || '')}</span>
                                <span class="text-xs font-mono text-walnut block">${escapeHtml(wine.winery || '')}</span>
                            </div>
                        </div>
                        <div class="flex flex-wrap justify-between items-baseline gap-2 text-xs font-mono text-walnut">
                            <span>${grp.dish_names.length > 1 ? "Maridaje compartido de la mesa" : "Maridaje individual del pase"}</span>
                            ${wine.glass_type ? `<span>Copa ${escapeHtml(wine.glass_type)}${wine.serving_temp_c ? ` · ${wine.serving_temp_c.toFixed(0)} °C` : ''}</span>` : ''}
                        </div>
                        <p class="print-course-note font-serif italic text-sm text-walnut/90">«${escapeHtml(wine.tagline || wine.tasting_notes || '')}»</p>
                    </div>
                `;
            }).join("");
            requestAnimationFrame(() => syncPrintLayoutOptions());
        }

        async function addCurrentMenuTrioToCellar() {
            if (!lastGeneratedMenuPlan) return;
            const entries = (lastGeneratedMenuPlan.bottle_groups && lastGeneratedMenuPlan.bottle_groups.length > 0)
                ? lastGeneratedMenuPlan.bottle_groups
                : (lastGeneratedMenuPlan.courses || []);
            let added = 0;
            for (const item of entries) {
                if (item.wine && item.wine.id) {
                    const ok = await postCellarAddition(item.wine.id, 1, item.wine.price_eur || 0, "Bodega Principal", `Velada: ${lastGeneratedMenuPlan.occasion}`, false);
                    if (ok) added += 1;
                }
            }
            if (added > 0) {
                await loadCellar();
                showToast(`${added} ${added === 1 ? "botella" : "botellas"} de la velada añadidas a Mi Bodega`, {
                    actionLabel: "Ir a Mi Bodega →",
                    onAction: () => switchTab("bodega")
                });
            }
        }

        /* --- Mi Bodega Personal & Analytics (Tab 4) --- */

        function populateCellarWineSelect() {
            const sel = document.getElementById("cellar-wine-select");
            if (!sel || allWines.length === 0) return;
            const sorted = [...allWines].sort((a, b) => a.name.localeCompare(b.name));
            sel.innerHTML = sorted.map(w =>
                `<option value="${escapeHtml(w.id)}">${escapeHtml(w.name)} — ${escapeHtml(w.appellation)} (${w.price_eur.toFixed(2)} €)</option>`
            ).join("");
            const priceInput = document.getElementById("cellar-price-input");
            if (priceInput && sorted[0]) priceInput.value = sorted[0].price_eur.toFixed(2);
        }

        function computeCellarVintageWindow(wine) {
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

        function setCellarWindowFilter(windowValue) {
            const aliasMap = { amber: "priority", gold: "aging", green: "ready" };
            cellarWindowFilter = aliasMap[windowValue] || windowValue || "all";
            document.querySelectorAll(".cellar-filter-btn").forEach(b => {
                const isMatch = b.getAttribute("data-window") === cellarWindowFilter;
                b.classList.toggle("is-active", isMatch);
                b.classList.toggle("bg-cream", !isMatch);
                b.classList.toggle("text-walnut", !isMatch);
            });
            document.querySelectorAll("#cellar-alert-quick-pills [data-alert-window]").forEach(b => {
                const mapped = aliasMap[b.getAttribute("data-alert-window")] || b.getAttribute("data-alert-window");
                b.classList.toggle("ring-2", mapped === cellarWindowFilter);
                b.classList.toggle("ring-bordeaux", mapped === cellarWindowFilter);
            });
            renderCellar();
        }

        async function loadCellar() {
            try {
                const [resItems, resAnalytics] = await Promise.all([
                    fetch("/api/v1/cellar"),
                    fetch("/api/v1/cellar/analytics")
                ]);
                if (!resItems.ok) return;
                cellarItems = await resItems.json();
                cellarAnalytics = resAnalytics.ok ? await resAnalytics.json() : null;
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

        function renderCellarAnalyticsInsights(analytics) {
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

        function updateCellarAnalyticsAndHeader() {
            let totalBottles = 0;
            let totalCost = 0;
            let totalMarketValue = 0;
            const regions = new Set();
            const styleCounts = {};
            let readyCount = 0;
            let priorityCount = 0;
            let agingCount = 0;

            cellarItems.forEach(item => {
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

            if (cellarAnalytics) {
                totalBottles = cellarAnalytics.total_bottles;
                totalCost = cellarAnalytics.total_acquisition_cost_eur;
                totalMarketValue = cellarAnalytics.total_market_value_eur;
            }
            const gainEur = cellarAnalytics ? cellarAnalytics.unrealized_gain_eur : (totalMarketValue - totalCost);
            const gainPct = cellarAnalytics ? cellarAnalytics.unrealized_gain_pct : (totalCost > 0 ? (gainEur / totalCost) * 100 : 0);

            // Header KPIs & Tab Badge
            document.getElementById("kpi-cellar-bottles").textContent = String(totalBottles);
            document.getElementById("kpi-cellar-value").textContent = `${totalMarketValue.toFixed(0)} €`;
            document.getElementById("tab-badge-bodega").textContent = String(totalBottles);

            // Bodega Tab KPIs
            document.getElementById("cellar-kpi-bottles").textContent = String(totalBottles);
            document.getElementById("cellar-kpi-refs").textContent = `${cellarItems.length} etiquetas distintas`;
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
                cellarAnalytics ? (cellarAnalytics.diversification_by_appellation || []).length : regions.size
            );
            const breakdownText = Object.entries(styleCounts).map(([k, v]) => `${k}: ${v}`).join(" · ");
            document.getElementById("cellar-style-breakdown").textContent = breakdownText || "Sin estilos registrados";
            document.getElementById("cellar-kpi-peak").textContent = `${readyCount} listas`;
            document.getElementById("cellar-kpi-peak-detail").textContent = `${priorityCount} prioritarias · ${agingCount} en guarda`;
            renderCellarAnalyticsInsights(cellarAnalytics);
        }

        function renderCellar() {
            updateCellarAnalyticsAndHeader();
            const listEl = document.getElementById("cellar-inventory-list");
            if (!listEl) return;

            const filtered = cellarItems.filter(item => {
                const w = item.wine || {};
                const win = computeCellarVintageWindow(item.wine);
                if (cellarWindowFilter !== "all" && win.status !== cellarWindowFilter) return false;
                if (cellarSearchQuery) {
                    const hay = `${w.name || item.wine_id} ${w.winery || ""} ${w.appellation || ""} ${item.storage_location || ""} ${item.notes || ""}`.toLowerCase();
                    if (!hay.includes(cellarSearchQuery)) return false;
                }
                return true;
            });

            if (cellarItems.length === 0) {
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
                        <div class="space-y-2 flex-1">
                            <div class="flex flex-wrap items-center gap-2 text-[10px] font-mono">
                                <span class="text-bordeaux uppercase font-semibold">${escapeHtml(w.appellation)}</span>
                                <span class="px-2 py-0.5 rounded border ${win.badgeClass}">${escapeHtml(win.label)}</span>
                                <span class="px-2 py-0.5 rounded bg-butter border border-espresso/10 text-walnut">${escapeHtml(item.storage_location || "Bodega Principal")}</span>
                            </div>
                            <div>
                                <h4 class="font-serif text-2xl text-espresso leading-tight">${escapeHtml(w.name)} <span class="text-base font-mono text-walnut">(${escapeHtml(w.vintage || "")})</span></h4>
                                <p class="text-xs font-mono text-walnut">${escapeHtml(w.winery)}</p>
                            </div>
                            ${item.notes ? `<p class="text-xs italic text-walnut bg-butter/45 px-2.5 py-1.5 rounded border-l-2 border-brass">${escapeHtml(item.notes)}</p>` : ''}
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
                btn.addEventListener("click", () => bridgeWineToAtlas(btn.getAttribute("data-bridge-atlas")));
            });
            listEl.querySelectorAll(".btn-cellar-carte").forEach(btn => {
                btn.addEventListener("click", () => {
                    const app = btn.getAttribute("data-bridge-carte") || "";
                    const wid = btn.getAttribute("data-wine-id") || "";
                    catalogSearchQuery = "";
                    catalogCountryFilter = "";
                    catalogTypeFilter = "";
                    catalogPriceFilter = "";
                    catalogDoFilter = app;
                    catalogCurrentPage = 1;
                    highlightedCatalogWineId = wid;
                    const searchEl = document.getElementById("catalog-search-input");
                    const countryEl = document.getElementById("catalog-country-filter");
                    const priceEl = document.getElementById("catalog-price-filter");
                    const doEl = document.getElementById("catalog-do-filter");
                    if (searchEl) searchEl.value = "";
                    if (countryEl) countryEl.value = "";
                    if (priceEl) priceEl.value = "";
                    populateCatalogFilters();
                    if (doEl) doEl.value = app;
                    renderWineCatalog();
                    switchTab("carte", true);
                    setTimeout(() => document.getElementById("catalog-section")?.scrollIntoView({ behavior: "smooth" }), 100);
                });
            });
        }

        async function postCellarAddition(wineId, quantity, priceEur, location, notes, showFeedback = true) {
            try {
                const res = await fetch("/api/v1/cellar", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        wine_id: wineId,
                        quantity: quantity,
                        purchase_price_eur: priceEur,
                        storage_location: location || "Bodega Principal",
                        notes: notes || ""
                    })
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
                        actionLabel: activeTab !== "bodega" ? "Ver Bodega →" : null,
                        onAction: () => switchTab("bodega")
                    });
                }
                return true;
            } catch (err) {
                console.error("Error adding to cellar:", err);
                showError("Error de red al guardar en Mi Bodega.");
                return false;
            }
        }

        async function quickAddWineToCellar(wineId, sourceLabel) {
            const wine = allWines.find(w => w.id === wineId);
            const price = wine ? wine.price_eur : 0;
            const note = sourceLabel ? `Añadido desde ${sourceLabel}` : "";
            await postCellarAddition(wineId, 1, price, "Bodega Principal", note, true);
        }

        async function handleCellarFormSubmit() {
            const wineId = document.getElementById("cellar-wine-select")?.value;
            const qty = parseInt(document.getElementById("cellar-qty-input")?.value || "1", 10);
            const price = parseFloat(document.getElementById("cellar-price-input")?.value || "0");
            const location = document.getElementById("cellar-location-input")?.value || "Bodega Principal";
            const notes = document.getElementById("cellar-notes-input")?.value || "";
            if (!wineId) return;
            const ok = await postCellarAddition(wineId, Math.max(1, qty), Math.max(0, price), location, notes, true);
            if (ok) {
                const notesEl = document.getElementById("cellar-notes-input");
                if (notesEl) notesEl.value = "";
            }
        }

        async function decrementCellarItem(itemId, quantity) {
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

        /* --- Alta Manual de Vinos en el Catálogo Global --- */

        function populateKnownWineriesDatalist() {
            const wineriesEl = document.getElementById("known-wineries-datalist");
            const appEl = document.getElementById("known-appellations-datalist");
            if (wineriesEl) {
                const wineries = [...new Set(allWines.map(w => w.winery).filter(Boolean))].sort();
                wineriesEl.innerHTML = wineries.map(w => `<option value="${escapeHtml(w)}"></option>`).join("");
            }
            if (appEl) {
                const apps = [...new Set(allRegions.map(r => r.appellation).filter(Boolean))].sort();
                appEl.innerHTML = apps.map(a => `<option value="${escapeHtml(a)}"></option>`).join("");
            }
        }

        function updateNewWineWineryHint() {
            const wineryVal = (document.getElementById("new-wine-winery")?.value || "").trim().toLowerCase();
            const hintEl = document.getElementById("new-wine-winery-hint");
            if (!hintEl) return;
            const match = wineryVal ? allWines.find(w => (w.winery || "").trim().toLowerCase() === wineryVal) : null;
            if (match) {
                hintEl.textContent = `Bodega reconocida (${match.appellation}, ${match.country}): se heredará su terroir automáticamente.`;
                hintEl.className = "text-[11px] font-mono text-sage font-medium";
            } else {
                hintEl.textContent = "Si la bodega es nueva en el catálogo, indica al menos la Denominación / D.O. o el País.";
                hintEl.className = "text-[11px] font-mono text-walnut/90";
            }
        }

        function openAddWineModal() {
            const modal = document.getElementById("add-wine-modal");
            const errEl = document.getElementById("add-wine-error");
            if (errEl) errEl.classList.add("hidden");
            populateKnownWineriesDatalist();
            updateNewWineWineryHint();
            if (modal) {
                modal.classList.remove("hidden");
                setTimeout(() => document.getElementById("new-wine-name")?.focus(), 40);
            }
        }

        function closeAddWineModal() {
            const modal = document.getElementById("add-wine-modal");
            if (modal) modal.classList.add("hidden");
        }

        async function handleCreateWineSubmit() {
            const errEl = document.getElementById("add-wine-error");
            const submitBtn = document.getElementById("btn-submit-add-wine");
            if (errEl) errEl.classList.add("hidden");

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
                if (resWines.ok) allWines = await resWines.json();
                if (resRegions.ok) allRegions = await resRegions.json();

                highlightedCatalogWineId = body.id;
                updateCatalogGlobalKpis();
                populateCatalogFilters();
                renderWineCatalog();
                populateCellarWineSelect();
                populateKnownWineriesDatalist();
                await Promise.all([
                    fetchRecommendation(),
                    generateMenuPlan(),
                    loadAtlasLayer(activeAtlasLayer)
                ]);

                document.getElementById("add-wine-form")?.reset();
                const vInput = document.getElementById("new-wine-vintage");
                if (vInput) vInput.value = "2020";
                closeAddWineModal();
                showToast(`${body.name} (${body.vintage}) añadido al catálogo y analizado en 5D`);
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

        window.addEventListener("DOMContentLoaded", init);
    </script>
</body>
</html>"""


def render_dashboard_html(
    wine_count: int = 200,
    region_count: int = 32,
    country_count: int = 4,
) -> str:
    """Render the dashboard HTML with live database KPI counters."""
    return (
        _DASHBOARD_TEMPLATE.replace("__KPI_WINES_COUNT__", str(wine_count))
        .replace("__KPI_REGIONS_COUNT__", str(region_count))
        .replace("__KPI_COUNTRIES_COUNT__", str(country_count))
    )


DASHBOARD_HTML: str = render_dashboard_html()
