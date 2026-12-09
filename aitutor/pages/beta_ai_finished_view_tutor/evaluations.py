"""Tutor-only, per-message summaries of persisted Beta AI trace evaluations."""

from dataclasses import dataclass, field
from typing import Any, Literal

import reflex as rx
from sqlmodel import Session, col, select

from aitutor.beta_ai.student_state import (
    BASIC_EVIDENCE_COMPLETENESS_THRESHOLD,
    BASIC_EVIDENCE_CORRECTNESS_THRESHOLD,
    BASIC_EVIDENCE_RELEVANCE_THRESHOLD,
    HIGHER_LEVEL_COMPLETENESS_THRESHOLD,
    HIGHER_LEVEL_CORRECTNESS_THRESHOLD,
    HIGHER_LEVEL_RELEVANCE_THRESHOLD,
    MISCONCEPTION_RESOLUTION_COMPLETENESS_THRESHOLD,
    MISCONCEPTION_RESOLUTION_CORRECTNESS_THRESHOLD,
    MISCONCEPTION_RESOLUTION_RELEVANCE_THRESHOLD,
    UNCLEAR_COMPLETENESS_THRESHOLD,
    UNCLEAR_CORRECTNESS_THRESHOLD,
    UNCLEAR_RELEVANCE_THRESHOLD,
)
from aitutor.models import BetaExerciseResult, BetaExerciseTraceLog

BadgeColor = Literal["amber", "blue", "gray", "green", "orange", "purple", "red"]


@dataclass
class EvaluationBadge:
    """One color-coded fact from a trace."""

    label: str
    color: BadgeColor = "gray"


@dataclass
class EvaluationMessage:
    """One conversation message plus its own student-turn evaluation."""

    role: str
    content: str
    badges: list[EvaluationBadge] = field(default_factory=list)


LEVELS = {
    "basic_understanding": "Basic",
    "explain_reasoning": "Explain",
    "apply_or_compare": "Apply",
}
PATTERNS = {
    "correct_but_incomplete": "Correct, incomplete",
    "sufficient_for_completion": "Sufficient",
    "misconception_present": "Misconception",
    "shallow_keyword_only": "Too shallow",
    "off_task": "Off task",
    "unclear": "Unclear",
    "help_seeking": "Help seeking",
    "tutor_derived_answer": "Tutor-derived",
}


NEXT_LEVELS = {
    "basic_understanding": "explain_reasoning",
    "explain_reasoning": "apply_or_compare",
}
SCORES = (
    ("Relevance", "task_relevance"),
    ("Correctness", "correctness"),
    ("Completeness", "completeness"),
)


def _level_label(level: str) -> str:
    return LEVELS.get(level, level.replace("_", " ").title())


def _level_badge(level: str, is_new_concept: bool) -> EvaluationBadge | None:
    """Show the question level and whether the tutor moved to a new concept."""
    if not level:
        return None
    heading = "New concept → " if is_new_concept else "Level: "
    return EvaluationBadge(heading + _level_label(level), "purple")


def _pattern_badge(pattern: str) -> EvaluationBadge | None:
    """Show the diagnosis pattern of the answer."""
    if not pattern:
        return None
    if pattern == "sufficient_for_completion":
        color: BadgeColor = "green"
    elif pattern in {"misconception_present", "off_task"}:
        color = "red"
    else:
        color = "blue"
    return EvaluationBadge(
        PATTERNS.get(pattern, pattern.replace("_", " ").title()), color
    )


def _score_thresholds(
    level: str, pattern: str, previous: dict[str, Any] | None
) -> tuple[float, float, float]:
    """Return the relevance, correctness and completeness thresholds of the turn."""
    if level == "basic_understanding":
        if previous and previous.get("active_misconceptions"):
            return (
                MISCONCEPTION_RESOLUTION_RELEVANCE_THRESHOLD,
                MISCONCEPTION_RESOLUTION_CORRECTNESS_THRESHOLD,
                MISCONCEPTION_RESOLUTION_COMPLETENESS_THRESHOLD,
            )
        return (
            BASIC_EVIDENCE_RELEVANCE_THRESHOLD,
            BASIC_EVIDENCE_CORRECTNESS_THRESHOLD,
            BASIC_EVIDENCE_COMPLETENESS_THRESHOLD,
        )
    if pattern == "unclear":
        return (
            UNCLEAR_RELEVANCE_THRESHOLD,
            UNCLEAR_CORRECTNESS_THRESHOLD,
            UNCLEAR_COMPLETENESS_THRESHOLD,
        )
    return (
        HIGHER_LEVEL_RELEVANCE_THRESHOLD,
        HIGHER_LEVEL_CORRECTNESS_THRESHOLD,
        HIGHER_LEVEL_COMPLETENESS_THRESHOLD,
    )


def _level_passed_in_turn(
    trace: dict[str, Any], previous_of_concept: dict[str, Any] | None, level: str
) -> bool:
    """Return whether this turn passed the level, not an earlier one."""
    status = trace.get("level_status")
    old_status = (
        previous_of_concept.get("level_status") if previous_of_concept else None
    )
    return (
        isinstance(status, dict)
        and status.get(level) == "passed"
        and (not isinstance(old_status, dict) or old_status.get(level) != "passed")
    )


def _score_badges(
    diagnosis: dict[str, Any],
    thresholds: tuple[float, float, float],
    passed: bool,
) -> list[EvaluationBadge]:
    """Show each score with its threshold; amber marks a narrow pass."""
    badges = []
    for (label, key), threshold in zip(SCORES, thresholds, strict=True):
        score = diagnosis.get(key)
        if not isinstance(score, (int, float)):
            continue
        score = max(0.0, min(1.0, float(score)))
        if score < threshold:
            color: BadgeColor = "red"
        elif passed and score - threshold <= 0.1:
            color = "amber"
        else:
            color = "green"
        badges.append(
            EvaluationBadge(f"{label} {score:.0%} · min {threshold:.0%}", color)
        )
    return badges


def _core_point_badge(
    trace: dict[str, Any], previous_of_concept: dict[str, Any] | None, level: str
) -> EvaluationBadge | None:
    """Show newly covered core points, or the coverage on the basic level."""
    covered = set(trace.get("cumulative_covered_core_point_ids") or [])
    missing = set(trace.get("cumulative_missing_core_point_ids") or [])
    old_covered = (
        set(previous_of_concept.get("cumulative_covered_core_point_ids") or [])
        if previous_of_concept
        else set()
    )
    total = len(covered | missing)
    if covered - old_covered:
        return EvaluationBadge(
            f"+{len(covered - old_covered)} core points · "
            f"{len(covered)}/{total} covered",
            "green",
        )
    if level == "basic_understanding" and total:
        return EvaluationBadge(
            f"Core points {len(covered)}/{total} covered",
            "red" if missing else "green",
        )
    return None


def _level_progress_badge(
    trace: dict[str, Any], level: str, passed: bool
) -> EvaluationBadge | None:
    """Show whether the level was passed in this turn or is still open."""
    if passed:
        next_level = NEXT_LEVELS.get(level)
        return EvaluationBadge(
            f"{_level_label(level)} passed"
            + (f" → {LEVELS[next_level]}" if next_level else ""),
            "green",
        )
    status = trace.get("level_status")
    if isinstance(status, dict) and level and status.get(level) != "passed":
        return EvaluationBadge(f"{_level_label(level)} still open", "red")
    return None


def _misconception_badge(
    trace: dict[str, Any], diagnosis: dict[str, Any]
) -> EvaluationBadge | None:
    if not trace.get("misconception_flag"):
        return None
    label = str(diagnosis.get("misconception_label") or "").strip()
    return EvaluationBadge(
        f"Misconception: {label}" if label else "Misconception detected", "red"
    )


def _action_badge(trace: dict[str, Any]) -> EvaluationBadge | None:
    if not trace.get("selected_action"):
        return None
    action = str(trace["selected_action"]).replace("_", " ").title()
    return EvaluationBadge(f"Next action: {action}", "blue")


def _badges(
    trace: dict[str, Any], previous: dict[str, Any] | None
) -> list[EvaluationBadge]:
    """Show the actual turn diagnosis, level transition and selected policy."""
    level = str(trace.get("current_question_level") or "")
    # Every persisted trace has a `concept_label` (see `build_turn_trace_entry`).
    same_concept = (
        previous is not None and previous["concept_label"] == trace["concept_label"]
    )
    previous_of_concept = previous if same_concept else None
    diagnosis = trace.get("latest_turn_diagnosis")
    if not isinstance(diagnosis, dict):
        diagnosis = trace
    pattern = str(
        diagnosis.get("diagnosis_pattern") or trace.get("final_pattern") or ""
    )
    passed = _level_passed_in_turn(trace, previous_of_concept, level)

    badges = [
        _level_badge(level, is_new_concept=previous is not None and not same_concept),
        _pattern_badge(pattern),
        *_score_badges(
            diagnosis, _score_thresholds(level, pattern, previous), passed=passed
        ),
        _core_point_badge(trace, previous_of_concept, level),
        _level_progress_badge(trace, level, passed),
        _misconception_badge(trace, diagnosis),
        _action_badge(trace),
    ]
    return [badge for badge in badges if badge is not None]


def evaluated_messages(
    session: Session,
    result: BetaExerciseResult | None,
    conversation: list[dict[str, Any]],
) -> list[EvaluationMessage]:
    """Attach ordered traces only to matching answers in the visible snapshot."""
    messages = [
        EvaluationMessage(
            role=str(item.get("role", "")), content=str(item.get("content", ""))
        )
        for item in conversation
    ]
    if result is None or result.id is None:
        return messages
    traces = session.exec(
        select(BetaExerciseTraceLog)
        .where(BetaExerciseTraceLog.beta_exercise_result_id == result.id)
        .order_by(col(BetaExerciseTraceLog.turn_index))
    ).all()
    student_indices = [
        i for i, message in enumerate(messages) if message.role == "student"
    ]
    previous: dict[str, Any] | None = None
    next_student = 0
    for trace in traces:
        # Some student messages never produced a trace. Match in conversation order
        # and stop once a trace's answer is absent from the visible snapshot.
        match = next(
            (
                position
                for position in range(next_student, len(student_indices))
                if messages[student_indices[position]].content == trace.student_answer
            ),
            None,
        )
        if match is None:
            break
        index = student_indices[match]
        next_student = match + 1
        entry = trace.trace_entry
        if isinstance(entry, dict):
            messages[index].badges = _badges(entry, previous)
            previous = entry
    return messages


def evaluation_badge(badge: EvaluationBadge) -> rx.Component:
    """Render a compact, color-coded fact from a trace."""
    return rx.badge(
        badge.label,
        color_scheme=badge.color,
        variant="soft",
        size="1",
    )


def evaluated_chat_message(message: EvaluationMessage) -> rx.Component:
    """Preserve the familiar chat bubble, adding badges under student answers."""
    from aitutor.pages.beta_ai_chat.components import chat_message

    return rx.vstack(
        chat_message({"role": message.role, "content": message.content}),
        rx.cond(
            message.role == "student",
            rx.flex(
                rx.foreach(message.badges, evaluation_badge),
                gap="0.35em",
                wrap="wrap",
                justify="end",
                width="100%",
                padding_right="0.25em",
            ),
        ),
        spacing="1",
        align="stretch",
        width="100%",
    )
