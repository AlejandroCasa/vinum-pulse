"""Deterministic sommelier progression planner for 3-to-7 course evening menus."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from app.schemas import (
    CourseInput,
    Dish,
    EveningBottleGroup,
    EveningCoursePairing,
    EveningMenuPlan,
    EveningMenuRequest,
    SensoryRadar,
    WineProfile,
    WineType,
)

if TYPE_CHECKING:
    from app.sommelier import SommelierEngine

_ORDINAL_LABELS: tuple[str, ...] = (
    "Primer Pase",
    "Segundo Pase",
    "Tercer Pase",
    "Cuarto Pase",
    "Quinto Pase",
    "Sexto Pase",
    "Séptimo Pase",
)

_CLOSING_COURSE_TYPES: frozenset[str] = frozenset({"postre", "quesos", "cierre"})

_BeamState = tuple[float, float, frozenset[str], list[tuple[WineProfile, float]]]


@dataclass(frozen=True)
class _ResolvedGroup:
    """Internal grouped-course structure for bottle optimization."""

    group_id: str
    group_label: str
    course_indices: list[int]
    course_items: list[tuple[CourseInput, Dish]]
    blended_sensory: SensoryRadar
    is_closing: bool


def compute_fridge_tip(wine: WineProfile) -> str:
    """Return plain-language refrigeration timing without enological jargon."""
    temp = wine.serving_temp_c
    if temp <= 9.0:
        return (
            f"Mételo en la nevera 90 min antes de servir (o 25 min en cubitera "
            f"con hielo y agua salada) para disfrutarlo bien frío ({temp:.0f} °C)."
        )
    if temp <= 13.0:
        return (
            f"Mételo en la nevera 45 min antes de servir para alcanzar su "
            f"punto fresco ideal ({temp:.0f} °C)."
        )
    if temp <= 16.0:
        return (
            f"Golpe de fresco: mételo en la nevera 20 min antes de servir "
            f"({temp:.0f} °C, nunca a temperatura ambiente cálida)."
        )
    return (
        f"Refrescar 15 min en nevera antes de servir ({temp:.0f} °C, "
        "temperatura de cueva fresca)."
    )


def compute_uncork_tip(wine: WineProfile) -> str:
    """Return plain-language aeration and uncorking guidance without jargon."""
    if wine.wine_type == WineType.VERMOUTH:
        return (
            "Servir muy frío en vaso bajo con hielo grande y un twist de piel "
            "de naranja o aceituna para despertar sus botánicos."
        )
    if wine.decant_minutes >= 45:
        return (
            f"Descorchar y decantar {wine.decant_minutes} min antes de sentaros "
            "a la mesa para que respire y suavice su fuerza."
        )
    if wine.decant_minutes > 0:
        return (
            f"Descorchar {wine.decant_minutes} min antes de servir para "
            "despertar sus aromas."
        )
    if wine.wine_type == WineType.SPARKLING:
        return (
            "Abrir justo al momento de servir inclinando la botella para "
            "conservar toda su burbuja fina."
        )
    return "Descorchar y servir directamente al momento; no requiere aireación previa."


def compute_vintage_status(
    wine: WineProfile, current_year: int = 2026
) -> tuple[str, str]:
    """Compute vintage semaphore color and plain-language drinking window."""
    age = max(0, current_year - wine.vintage)
    peak_end = wine.vintage + wine.aging_potential_years
    if wine.aging_potential_years >= 15 and current_year <= peak_end:
        return (
            "gold",
            f"Gran Reserva en plenitud · ventana {wine.vintage + 2}-{peak_end}",
        )
    if age <= 2 and wine.aging_potential_years <= 5:
        return (
            "green",
            f"Joven y vibrante hoy · ventana óptima {wine.vintage}-{peak_end}",
        )
    if current_year <= peak_end:
        return (
            "green",
            f"En su cumbre hoy · ventana óptima {wine.vintage + 1}-{peak_end}",
        )
    return (
        "amber",
        f"Reserva de guarda evolucionado · ventana {wine.vintage}-{peak_end}",
    )


_AMBIENCE_TIPS: tuple[tuple[tuple[str, ...], str], ...] = (
    (
        ("romántica", "romantica"),
        (
            "Luz tenue cálida, música acústica suave a volumen bajo y copas "
            "preparadas por comensal para disfrutar la evolución sin mezclar aromas."
        ),
    ),
    (
        ("barbacoa", "amigos"),
        (
            "Ambiente distendido al aire libre, cubitera amplia con hielo para "
            "los blancos y servicio dinámico con copas amplias para los tintos."
        ),
    ),
    (
        ("familiar", "domingo"),
        (
            "Mesa amplia con mantel de lino, decantador listo para el tinto "
            "principal y servicio pausado al compás de cada plato."
        ),
    ),
    (
        ("tapas", "tardeo"),
        (
            "Pizarra con los pintxos, copas tulipa y vasos bajos a mano, y ritmo "
            "ágil para maridar cada bocado en su punto óptimo."
        ),
    ),
)


def compute_ambience_tip(occasion: str) -> str:
    """Suggest table atmosphere and glassware setup tailored to the occasion."""
    low = occasion.lower()
    for keywords, tip in _AMBIENCE_TIPS:
        if any(kw in low for kw in keywords):
            return tip
    return (
        "Ambiente relajado, copas adecuadas a cada estilo y temperatura de "
        "servicio cuidada para disfrutar cada maridaje."
    )


def blend_sensory_profiles(dishes: list[Dish]) -> SensoryRadar:
    """Compute the mean 5D sensory target across one or more grouped dishes."""
    count = float(len(dishes))
    return SensoryRadar(
        body=round(sum(d.target_sensory.body for d in dishes) / count, 2),
        acidity=round(sum(d.target_sensory.acidity for d in dishes) / count, 2),
        tannins=round(sum(d.target_sensory.tannins for d in dishes) / count, 2),
        fruit=round(sum(d.target_sensory.fruit for d in dishes) / count, 2),
        oak=round(sum(d.target_sensory.oak for d in dishes) / count, 2),
    )


def build_progression_summary(
    wines: list[WineProfile], valid: bool, total_courses: int | None = None
) -> str:
    """Generate concise editorial narrative of a 1-to-7 bottle sensory trajectory."""
    n_bottles = len(wines)
    n_courses = total_courses or n_bottles
    if n_bottles == 1:
        sole = wines[0]
        return (
            f"Velada armonizada con 1 botella versátil ({sole.name}, "
            f"{sole.appellation}) seleccionada para acompañar los {n_courses} "
            "pases de forma continua."
        )

    first = wines[0]
    last = wines[-1]
    stage_note = (
        f"{n_courses} pases en {n_bottles} botellas"
        if n_courses != n_bottles
        else f"{n_courses} pases"
    )
    if valid:
        mid = wines[n_bottles // 2]
        return (
            f"Progresión armónica en {stage_note}: iniciamos con la frescura ágil de "
            f"{first.name} ({first.appellation}), crecemos hacia la estructura de "
            f"{mid.name} ({mid.appellation}), y culminamos con la riqueza envolvente "
            f"de {last.name} ({last.appellation})."
        )
    names = ", ".join(w.name for w in wines[:-1])
    return (
        f"Progresión audaz de contrastes en {stage_note} entre {names} y {last.name}, "
        "con alternancia de sensaciones diseñada para realzar cada plato."
    )


def validate_course_dishes(
    engine: SommelierEngine, request: EveningMenuRequest
) -> list[tuple[CourseInput, Dish]]:
    """Retrieve and validate all requested course dishes from engine catalog."""
    resolved: list[tuple[CourseInput, Dish]] = []
    for course in request.resolved_courses():
        dish = engine.get_dish_by_id(course.dish_id)
        if not dish:
            raise ValueError(
                f"Dish '{course.dish_id}' not found in gastronomic catalog."
            )
        resolved.append((course, dish))
    return resolved


def _build_group_label(
    custom_label: str | None,
    indices: list[int],
    items: list[tuple[CourseInput, Dish]],
) -> str:
    """Build display label for a single-course or multi-course bottle group."""
    if custom_label:
        return custom_label
    if len(indices) == 1:
        idx = indices[0]
        ordinal = (
            _ORDINAL_LABELS[idx] if idx < len(_ORDINAL_LABELS) else f"Pase {idx + 1}"
        )
        return f"{ordinal} · {items[0][0].course_type}"
    nums_str = ", ".join(str(i + 1) for i in indices)
    return f"Vino Compartido · Pases {nums_str}"


def _resolve_bottle_groups(
    request: EveningMenuRequest,
    course_dishes: list[tuple[CourseInput, Dish]],
) -> list[_ResolvedGroup]:
    """Assemble ordered bottle groups with blended 5D sensory targets."""
    resolved_groups: list[_ResolvedGroup] = []
    for g_idx, (custom_label, indices) in enumerate(request.resolved_groups()):
        items = [course_dishes[i] for i in indices]
        dishes = [dish for _, dish in items]
        last_type = items[-1][0].course_type.strip().lower()
        resolved_groups.append(
            _ResolvedGroup(
                group_id=f"group-{g_idx + 1}",
                group_label=_build_group_label(custom_label, indices, items),
                course_indices=indices,
                course_items=items,
                blended_sensory=blend_sensory_profiles(dishes),
                is_closing=last_type in _CLOSING_COURSE_TYPES,
            )
        )
    return resolved_groups


def check_budget_viability(
    wines: list[WineProfile], total_budget_eur: float, bottle_count: int
) -> None:
    """Ensure catalog has enough wines and budget covers the cheapest N bottles."""
    if len(wines) < bottle_count:
        raise ValueError(
            f"Not enough wines in catalog to plan a {bottle_count}-bottle menu."
        )
    cheapest = sorted(wines, key=lambda w: w.price_eur)[:bottle_count]
    min_budget = sum(w.price_eur for w in cheapest)
    if total_budget_eur < min_budget:
        raise ValueError(
            f"Total budget of {total_budget_eur:.2f} EUR is insufficient for a "
            f"{bottle_count}-bottle evening menu plan."
        )


def get_target_candidates(
    all_wines: list[WineProfile],
    target_sensory: SensoryRadar,
    engine: SommelierEngine,
    max_bottle_price: float,
) -> list[tuple[float, WineProfile]]:
    """Return top sensory-matched and economical wine candidates for a profile."""
    affordable = [w for w in all_wines if w.price_eur <= max_bottle_price]
    scored = [
        (engine.compute_compatibility_score(target_sensory, w.sensory), w)
        for w in affordable
    ]
    scored.sort(key=lambda item: item[0], reverse=True)
    top_picks = scored[:12]
    cheapest = sorted(scored, key=lambda item: item[1].price_eur)[:6]
    combined: dict[str, tuple[float, WineProfile]] = {}
    for sc, wine in top_picks + cheapest:
        combined[wine.id] = (sc, wine)
    return list(combined.values())


def _compute_suffix_min_costs(
    sorted_prices: list[float], bottle_count: int
) -> list[float]:
    """Precompute minimum remaining cost after each bottle group index."""
    return [sum(sorted_prices[: bottle_count - 1 - i]) for i in range(bottle_count)]


def _progression_bonus(
    chosen: list[tuple[WineProfile, float]], wine: WineProfile, is_closing: bool
) -> float:
    """Reward light-to-full body progression on non-closing stages."""
    if not chosen or is_closing:
        return 0.0
    prev_body = chosen[-1][0].sensory.body
    return 3.0 if prev_body <= wine.sensory.body + 0.5 else 0.0


def _expand_beam_step(
    beam: list[_BeamState],
    candidates: list[tuple[float, WineProfile]],
    budget: float,
    remaining_min: float,
    is_closing: bool,
    beam_width: int = 60,
) -> list[_BeamState]:
    """Advance deterministic beam search by one bottle while honoring budget."""
    next_states: list[_BeamState] = []
    for total_score, total_cost, used_ids, chosen in beam:
        for cand_score, wine in candidates:
            if wine.id in used_ids:
                continue
            new_cost = total_cost + wine.price_eur
            if new_cost + remaining_min > budget + 1e-6:
                continue
            bonus = _progression_bonus(chosen, wine, is_closing)
            next_states.append(
                (
                    total_score + cand_score + bonus,
                    new_cost,
                    used_ids | {wine.id},
                    [*chosen, (wine, cand_score)],
                )
            )
    next_states.sort(key=lambda st: (st[0], -st[1]), reverse=True)
    return next_states[:beam_width]


def _greedy_budget_fallback(
    all_wines: list[WineProfile],
    groups: list[_ResolvedGroup],
    engine: SommelierEngine,
    budget: float,
) -> list[tuple[WineProfile, float]]:
    """Select cheapest-compatible distinct wines when beam search hits tight budgets."""
    sorted_cheapest = sorted(all_wines, key=lambda w: w.price_eur)
    chosen: list[tuple[WineProfile, float]] = []
    used: set[str] = set()
    spent = 0.0
    for idx, grp in enumerate(groups):
        remaining = len(groups) - 1 - idx
        avail = [w for w in sorted_cheapest if w.id not in used]
        reserve = sum(w.price_eur for w in avail[:remaining])
        max_price = budget - spent - reserve
        valid = [w for w in avail if w.price_eur <= max_price + 1e-6]
        if not valid:
            raise ValueError(
                f"Total budget of {budget:.2f} EUR is insufficient for a "
                f"{len(groups)}-bottle evening menu plan."
            )
        best_wine = max(
            valid,
            key=lambda w: engine.compute_compatibility_score(
                grp.blended_sensory, w.sensory
            ),
        )
        score = engine.compute_compatibility_score(
            grp.blended_sensory, best_wine.sensory
        )
        chosen.append((best_wine, score))
        used.add(best_wine.id)
        spent += best_wine.price_eur
    return chosen


def select_group_wines(
    engine: SommelierEngine,
    groups: list[_ResolvedGroup],
    budget: float,
) -> list[tuple[WineProfile, float]]:
    """Select M distinct wines (one per bottle group) maximizing pairing & flow."""
    all_wines = engine.get_wines(limit=500)
    m = len(groups)
    check_budget_viability(all_wines, budget, m)

    sorted_prices = sorted(w.price_eur for w in all_wines)
    min_others = sum(sorted_prices[: m - 1])
    max_single = budget - min_others
    suffix_min = _compute_suffix_min_costs(sorted_prices, m)

    beam: list[_BeamState] = [(0.0, 0.0, frozenset(), [])]
    for idx, grp in enumerate(groups):
        candidates = get_target_candidates(
            all_wines, grp.blended_sensory, engine, max_single
        )
        beam = _expand_beam_step(
            beam=beam,
            candidates=candidates,
            budget=budget,
            remaining_min=suffix_min[idx],
            is_closing=grp.is_closing,
        )
        if not beam:
            return _greedy_budget_fallback(all_wines, groups, engine, budget)

    return beam[0][3]


def _build_course_sommelier_note(
    idx: int,
    total: int,
    course_type: str,
    dish: Dish,
    wine: WineProfile,
    shared_count: int = 1,
) -> str:
    """Generate a tailored sommelier note for a course position and style."""
    shared_prefix = (
        f"[Vino común para {shared_count} pases] " if shared_count > 1 else ""
    )
    if idx == 0:
        return (
            f"{shared_prefix}Apertura ({course_type}) con {wine.name}: frescura y "
            f"vivacidad ideales para abrir boca con {dish.name}."
        )
    if idx == total - 1:
        return (
            f"{shared_prefix}Broche final ({course_type}) con {wine.name}: riqueza "
            f"aromática y equilibrio para culminar el menú junto a {dish.name}."
        )
    return (
        f"{shared_prefix}Pase de {course_type} con {wine.name}: equilibrio de cuerpo "
        f"y matices aromáticos diseñado para armonizar con {dish.name}."
    )


def _build_group_sommelier_note(grp: _ResolvedGroup, wine: WineProfile) -> str:
    """Generate bottle-group level rationale covering all accompanied dishes."""
    dish_list = " + ".join(dish.name for _, dish in grp.course_items)
    if len(grp.course_items) == 1:
        return (
            f"Botella dedicada para {dish_list} con {wine.name} ({wine.appellation})."
        )
    return (
        f"Vino puente optimizado para acompañar conjuntamente {dish_list} "
        f"con {wine.name} ({wine.appellation})."
    )


def build_evening_course_pairing(
    course_number: int,
    course_type: str,
    course_title: str,
    dish: Dish,
    wine: WineProfile,
    score: float,
    sommelier_note: str,
    group_id: str = "",
    group_label: str = "",
    shared_with_courses: list[int] | None = None,
) -> EveningCoursePairing:
    """Assemble a single course pairing schema with temperature and opening tips."""
    sem, label = compute_vintage_status(wine)
    return EveningCoursePairing(
        course_number=course_number,
        course_type=course_type,
        course_title=course_title,
        dish=dish,
        wine=wine,
        compatibility_score=score,
        fridge_tip=compute_fridge_tip(wine),
        uncork_tip=compute_uncork_tip(wine),
        vintage_semaphore=sem,
        vintage_status_label=label,
        sommelier_note=sommelier_note,
        group_id=group_id,
        group_label=group_label,
        shared_with_courses=shared_with_courses or [course_number],
    )


def _assemble_courses_and_groups(
    engine: SommelierEngine,
    groups: list[_ResolvedGroup],
    selected_wines: list[tuple[WineProfile, float]],
    total_courses: int,
) -> tuple[list[EveningCoursePairing], list[EveningBottleGroup]]:
    """Expand group wine selections into course pairings and bottle group cards."""
    by_course_idx: dict[int, EveningCoursePairing] = {}
    bottle_groups: list[EveningBottleGroup] = []

    for grp, (wine, group_score) in zip(groups, selected_wines, strict=True):
        course_nums = [i + 1 for i in grp.course_indices]
        course_titles: list[str] = []
        dish_names: list[str] = []

        for idx, (course_in, dish) in zip(
            grp.course_indices, grp.course_items, strict=True
        ):
            ordinal = (
                _ORDINAL_LABELS[idx]
                if idx < len(_ORDINAL_LABELS)
                else f"Pase {idx + 1}"
            )
            title = f"{ordinal} · {course_in.course_type}"
            course_titles.append(title)
            dish_names.append(dish.name)
            course_score = engine.compute_compatibility_score(
                dish.target_sensory, wine.sensory
            )
            note = _build_course_sommelier_note(
                idx=idx,
                total=total_courses,
                course_type=course_in.course_type,
                dish=dish,
                wine=wine,
                shared_count=len(grp.course_indices),
            )
            by_course_idx[idx] = build_evening_course_pairing(
                course_number=idx + 1,
                course_type=course_in.course_type,
                course_title=title,
                dish=dish,
                wine=wine,
                score=course_score,
                sommelier_note=note,
                group_id=grp.group_id,
                group_label=grp.group_label,
                shared_with_courses=course_nums,
            )

        sem, win_label = compute_vintage_status(wine)
        bottle_groups.append(
            EveningBottleGroup(
                group_id=grp.group_id,
                group_label=grp.group_label,
                course_numbers=course_nums,
                course_titles=course_titles,
                dish_names=dish_names,
                wine=wine,
                compatibility_score=group_score,
                blended_sensory=grp.blended_sensory,
                fridge_tip=compute_fridge_tip(wine),
                uncork_tip=compute_uncork_tip(wine),
                vintage_semaphore=sem,
                vintage_status_label=win_label,
                sommelier_note=_build_group_sommelier_note(grp, wine),
            )
        )

    ordered_courses = [by_course_idx[i] for i in range(total_courses)]
    return ordered_courses, bottle_groups


def build_evening_menu_plan(
    engine: SommelierEngine, request: EveningMenuRequest
) -> EveningMenuPlan:
    """Design a 3-to-7 course evening wine progression with optional grouping."""
    course_dishes = validate_course_dishes(engine, request)
    groups = _resolve_bottle_groups(request, course_dishes)
    selected = select_group_wines(engine, groups, request.total_budget_eur)
    total_courses = len(course_dishes)

    pairings, bottle_groups = _assemble_courses_and_groups(
        engine=engine,
        groups=groups,
        selected_wines=selected,
        total_courses=total_courses,
    )

    wines = [wine for wine, _ in selected]
    if len(wines) >= 2:
        peak_body = max(w.sensory.body for w in wines[1:])
        progression_valid = wines[0].sensory.body <= peak_body + 0.5
    else:
        progression_valid = True

    total_price = round(sum(w.price_eur for w in wines), 2)
    avg_score = round(
        sum(c.compatibility_score for c in pairings) / float(total_courses), 1
    )

    return EveningMenuPlan(
        occasion=request.occasion,
        occasion_ambience_tip=compute_ambience_tip(request.occasion),
        total_budget_eur=request.total_budget_eur,
        total_price_eur=total_price,
        total_bottles=len(bottle_groups),
        average_compatibility_score=avg_score,
        progression_valid=progression_valid,
        progression_summary=build_progression_summary(
            wines, progression_valid, total_courses=total_courses
        ),
        courses=pairings,
        bottle_groups=bottle_groups,
        printable_card_title=f"Menú Maridaje Sommelier · {request.occasion}",
    )
