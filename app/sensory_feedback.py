"""Bounded soft sensory feedback bias derived from cellar ratings and uncorks."""

from __future__ import annotations

from collections.abc import Sequence

from app.schemas import SensoryBiasVector, SensoryRadar

MAX_SENSORY_BIAS: float = 0.6
_NEUTRAL_RATING: float = 3.0
_NEUTRAL_SENSORY: float = 5.5
_SENSORY_HALF_SPAN: float = 4.5
_FULL_CONFIDENCE_SAMPLES: float = 3.0

FeedbackSample = tuple[int, float, float, float, float, float]


def _clamp(value: float, low: float, high: float) -> float:
    """Clamp float value into inclusive [low, high] bounds."""
    return max(low, min(high, value))


def is_nonzero_bias(bias: SensoryBiasVector | None) -> bool:
    """Return True when any sensory dimension carries a non-zero bias delta."""
    if bias is None:
        return False
    return any(
        abs(val) > 1e-9
        for val in (bias.body, bias.acidity, bias.tannins, bias.fruit, bias.oak)
    )


def compute_sensory_bias_from_samples(
    samples: Sequence[FeedbackSample],
) -> SensoryBiasVector:
    """Compute soft, bounded per-axis bias from (rating, body..oak) tuples."""
    valid = [s for s in samples if 1 <= s[0] <= 5]
    count = len(valid)
    if count == 0:
        return SensoryBiasVector(sample_count=0)

    accum = [0.0, 0.0, 0.0, 0.0, 0.0]
    for rating, body, acidity, tannins, fruit, oak in valid:
        rating_weight = (float(rating) - _NEUTRAL_RATING) / 2.0
        dims = (body, acidity, tannins, fruit, oak)
        for idx, dim_val in enumerate(dims):
            centered = (dim_val - _NEUTRAL_SENSORY) / _SENSORY_HALF_SPAN
            accum[idx] += rating_weight * centered

    damping = min(1.0, float(count) / _FULL_CONFIDENCE_SAMPLES)
    deltas = [
        round(
            _clamp((total / float(count)) * MAX_SENSORY_BIAS * damping, -0.6, 0.6),
            3,
        )
        for total in accum
    ]
    return SensoryBiasVector(
        body=deltas[0],
        acidity=deltas[1],
        tannins=deltas[2],
        fruit=deltas[3],
        oak=deltas[4],
        sample_count=count,
    )


def apply_sensory_bias(
    target: SensoryRadar,
    bias: SensoryBiasVector | None,
) -> SensoryRadar:
    """Return a target sensory radar softly shifted by a bounded user bias vector."""
    if not is_nonzero_bias(bias) or bias is None:
        return target
    return SensoryRadar(
        body=round(_clamp(target.body + bias.body, 1.0, 10.0), 3),
        acidity=round(_clamp(target.acidity + bias.acidity, 1.0, 10.0), 3),
        tannins=round(_clamp(target.tannins + bias.tannins, 1.0, 10.0), 3),
        fruit=round(_clamp(target.fruit + bias.fruit, 1.0, 10.0), 3),
        oak=round(_clamp(target.oak + bias.oak, 1.0, 10.0), 3),
    )
