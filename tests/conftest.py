"""Pytest configuration ensuring isolated offline runs even when a local .env exists."""

from __future__ import annotations

import os

# Prevent local developer .env PostgreSQL bridges from leaking into unit tests.
os.environ.setdefault("VINUM_GASTRONOMY_PG_URL", "")
