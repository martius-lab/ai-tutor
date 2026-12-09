"""Regression tests for the shared Classic and Level AI exercise views."""

from datetime import UTC, datetime
from unittest.mock import Mock
from zoneinfo import ZoneInfo

import pytest

from aitutor import routes
from aitutor.global_vars import TIME_ZONE
from aitutor.models import BetaExercise, Exercise
from aitutor.pages.lecture_exercises.state import ExerciseCard, LectureExercisesState
from aitutor.utilities.exercises import ExerciseWithDeadline, next_due_exercise
from aitutor.utilities.helper_functions import deadline_sort_key


@pytest.mark.parametrize(
    "deadline,expected",
    [
        (None, datetime.max.replace(tzinfo=ZoneInfo(TIME_ZONE))),
        (
            datetime(2026, 1, 1, 12, tzinfo=UTC).replace(tzinfo=None),
            datetime(2026, 1, 1, 12, tzinfo=ZoneInfo(TIME_ZONE)),
        ),
        (
            datetime(2026, 1, 1, 12, tzinfo=UTC),
            datetime(2026, 1, 1, 12, tzinfo=UTC),
        ),
    ],
)
def test_shared_deadline_sorting_compares_naive_and_aware_deadlines(deadline, expected):
    assert deadline_sort_key(deadline) == expected


def exercise_card(*, beta: bool, overdue: bool, submitted: bool) -> ExerciseCard:
    return ExerciseCard(
        id=1,
        title="Exercise",
        description="Description",
        deadline=datetime(2026, 1, 1, 12, tzinfo=UTC),
        deadline_exceeded=overdue,
        is_hidden=False,
        is_beta=beta,
        is_submitted=submitted,
        submit_time_stamp="",
        tags=[],
        chat_route=f"{routes.BETA_AI_CHAT}/2/1" if beta else f"{routes.CHAT}/1",
    )


@pytest.mark.parametrize("beta", [False, True])
def test_expired_exercises_keep_chat_routes_and_existing_filters(beta):
    card = exercise_card(beta=beta, overdue=True, submitted=False)
    state = Mock(
        spec=LectureExercisesState,
        exercise_cards=[card],
        show_closed_exercises=True,
        show_submitted_exercises=True,
    )
    LectureExercisesState._fill_exercise_groups(state)
    assert state.closed_deadline_exercises == [card]
    assert card.chat_route == (
        f"{routes.BETA_AI_CHAT}/2/1" if beta else f"{routes.CHAT}/1"
    )
    state.show_closed_exercises = False
    LectureExercisesState._fill_exercise_groups(state)
    assert state.closed_deadline_exercises == []


def test_next_due_exercise_compares_both_types_and_links_level_chats():
    # Classic deadlines come from a timestamptz column, i.e. as UTC times; level
    # deadlines are stored without time zone and hold TIME_ZONE wall-clock time.
    classic = Exercise(
        id=1,
        lecture_id=2,
        title="Classic",
        deadline=datetime(2099, 1, 1, 11, tzinfo=UTC),
    )
    level = BetaExercise(
        id=3,
        lecture_id=2,
        title="Level",
        deadline=datetime(2099, 1, 1, 11, 30, tzinfo=UTC).replace(tzinfo=None),
    )
    assert next_due_exercise([(classic, None), (level, None)]) == ExerciseWithDeadline(
        3,
        "Level",
        datetime(2099, 1, 1, 11, 30, tzinfo=ZoneInfo(TIME_ZONE)),
        f"{routes.BETA_AI_CHAT}/2/3",
    )
