"""Badges that mark the exercise type in lists and headers."""

import reflex as rx

from aitutor.global_vars import (
    CLASSIC_AI_BADGE_COLOR_SCHEME,
    LEVEL_AI_BADGE_COLOR_SCHEME,
)
from aitutor.language_state import LanguageState


def level_ai_badge() -> rx.Component:
    """Render the shared badge for Level AI exercises."""
    return rx.badge(
        LanguageState.level_ai_badge_label, color_scheme=LEVEL_AI_BADGE_COLOR_SCHEME
    )


def classic_ai_badge() -> rx.Component:
    """Render the badge for Classic AI exercises."""
    return rx.badge(
        LanguageState.classic_ai_badge_label,
        color_scheme=CLASSIC_AI_BADGE_COLOR_SCHEME,
    )
