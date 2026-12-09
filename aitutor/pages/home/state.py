"""The state for the home page."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

import reflex as rx
from sqlmodel import Session, and_, func, or_, select

from aitutor import routes
from aitutor.auth.protection import state_require_login
from aitutor.auth.state import SessionState
from aitutor.global_vars import TIME_ZONE
from aitutor.models import (
    BetaExercise,
    BetaExerciseResult,
    Exercise,
    ExerciseResult,
    Lecture,
    LinkUserLecture,
)
from aitutor.utilities.helper_functions import deadline_sort_key, to_tz_aware


@dataclass
class HomeExerciseCard:
    """Common home card data for Classic AI and Beta AI exercises."""

    title: str
    deadline: datetime | None
    is_beta: bool
    is_submitted: bool
    chat_route: str


LectureExerciseGroup = tuple[Lecture, list[HomeExerciseCard]]
ExerciseCardRow = tuple[HomeExerciseCard, Lecture]


def build_home_classic_exercises_statement(
    *,
    userinfo_id: int,
    user_id: int,
    is_global_admin: bool,
    now: datetime,
    lecture_id: int | None = None,
):
    """Build the query for visible Classic AI exercises, optionally of one lecture."""
    stmt = (
        select(Exercise, ExerciseResult, Lecture)
        .join(Lecture)
        .join(
            ExerciseResult,
            and_(
                Exercise.id == ExerciseResult.exercise_id,
                ExerciseResult.userinfo_id == userinfo_id,
            ),
            isouter=True,
        )
        .where(
            Exercise.is_hidden.is_(False),  # type: ignore[attr-defined]
            or_(
                Exercise.deadline == None,
                Exercise.deadline > now,  # type: ignore[operator]
            ),
        )
    )
    if lecture_id is not None:
        stmt = stmt.where(Exercise.lecture_id == lecture_id)

    if not is_global_admin:
        stmt = stmt.join(
            LinkUserLecture,
            and_(
                LinkUserLecture.lecture_id == Lecture.id,
                LinkUserLecture.user_id == user_id,
            ),
        )

    return stmt.order_by(
        func.lower(Lecture.lecture_name),
        Exercise.deadline,  # type: ignore[arg-type]
    )


def build_home_beta_exercises_statement(
    *,
    userinfo_id: int,
    user_id: int,
    is_global_admin: bool,
    now: datetime,
    lecture_id: int | None = None,
):
    """Build the query for visible Beta AI exercises, optionally of one lecture."""
    stmt = (
        select(BetaExercise, BetaExerciseResult, Lecture)
        .join(Lecture)
        .join(
            BetaExerciseResult,
            and_(
                BetaExercise.id == BetaExerciseResult.beta_exercise_id,
                BetaExerciseResult.userinfo_id == userinfo_id,
            ),
            isouter=True,
        )
        .where(
            BetaExercise.is_hidden.is_(False),  # type: ignore[attr-defined]
            or_(
                BetaExercise.deadline == None,
                BetaExercise.deadline > now,  # type: ignore[operator]
            ),
        )
    )
    if lecture_id is not None:
        stmt = stmt.where(BetaExercise.lecture_id == lecture_id)

    if not is_global_admin:
        stmt = stmt.join(
            LinkUserLecture,
            and_(
                LinkUserLecture.lecture_id == Lecture.id,
                LinkUserLecture.user_id == user_id,
            ),
        )

    return stmt.order_by(
        func.lower(Lecture.lecture_name),
        BetaExercise.deadline,  # type: ignore[arg-type]
    )


def load_exercise_cards(
    session: Session,
    *,
    userinfo_id: int,
    user_id: int,
    is_global_admin: bool,
    lecture_id: int | None = None,
) -> list[ExerciseCardRow]:
    """
    Load the started, visible exercises of both types whose deadline is still open.

    Without a lecture id, the exercises of all lectures of the user are loaded.
    The rows are sorted by lecture name and deadline.
    """
    now = datetime.now(ZoneInfo(TIME_ZONE))
    classic_stmt = build_home_classic_exercises_statement(
        userinfo_id=userinfo_id,
        user_id=user_id,
        is_global_admin=is_global_admin,
        now=now,
        lecture_id=lecture_id,
    )
    beta_stmt = build_home_beta_exercises_statement(
        userinfo_id=userinfo_id,
        user_id=user_id,
        is_global_admin=is_global_admin,
        now=now,
        lecture_id=lecture_id,
    )

    card_rows: list[ExerciseCardRow] = [
        (
            HomeExerciseCard(
                title=exercise.title,
                deadline=exercise.deadline,
                is_beta=False,
                is_submitted=bool(result and result.finished_conversation),
                chat_route=f"{routes.CHAT}/{exercise.id}",
            ),
            lecture,
        )
        for exercise, result, lecture in session.exec(classic_stmt).all()
        if exercise.is_started
    ]
    card_rows.extend(
        (
            HomeExerciseCard(
                title=exercise.title,
                deadline=exercise.deadline,
                is_beta=True,
                is_submitted=bool(result and result.finished_conversation),
                chat_route=f"{routes.BETA_AI_CHAT}/{exercise.lecture_id}/{exercise.id}",
            ),
            lecture,
        )
        for exercise, result, lecture in session.exec(beta_stmt).all()
        if exercise.is_started
    )
    card_rows.sort(
        key=lambda row: (
            row[1].lecture_name.lower(),
            deadline_sort_key(row[0].deadline),
        )
    )
    return card_rows


class ExerciseProgressMixin(rx.State, mixin=True):
    """Dashboard values of the home page and the lecture overview page."""

    exercise_cards: list[HomeExerciseCard] = []

    @rx.var
    def completed_exercises_num(self) -> int:
        """Number of completed exercises."""
        return len(
            [exercise for exercise in self.exercise_cards if exercise.is_submitted]
        )

    @rx.var
    def progress_value(self) -> int:
        """Progress value for the progress bar."""
        total = len(self.exercise_cards)
        return int((self.completed_exercises_num / total) * 100) if total > 0 else 100

    @rx.var
    def next_deadline_task(self) -> str:
        """Next task with deadline."""
        time_now = datetime.now(ZoneInfo(TIME_ZONE))
        tasks: list[tuple[str, datetime]] = []
        for exercise in self.exercise_cards:
            if exercise.deadline is None or exercise.is_submitted:
                continue

            deadline = to_tz_aware(exercise.deadline)
            if deadline > time_now:
                tasks.append((exercise.title, deadline))

        if not tasks:
            return ""

        title, deadline = min(tasks, key=lambda t: t[1])
        local_deadline = deadline.astimezone(ZoneInfo(TIME_ZONE))
        return f"{title} – {local_deadline.strftime('%d.%m.%Y, %H:%M')}"


class HomeState(ExerciseProgressMixin, SessionState):
    """The state for the home page."""

    lecture_exercise_groups: list[LectureExerciseGroup] = []

    @rx.event
    @state_require_login()
    def on_load(self):
        """Load exercises when the home page is loaded."""
        self._global_load()

        assert self._authenticated_user_info is not None
        assert self._authenticated_user_info.id is not None
        assert self.authenticated_user is not None
        assert self.authenticated_user.id is not None
        with rx.session() as session:
            card_rows = load_exercise_cards(
                session,
                userinfo_id=self._authenticated_user_info.id,
                user_id=self.authenticated_user.id,
                is_global_admin=self.is_global_admin,
            )
        self.exercise_cards = [exercise for exercise, _ in card_rows]
        self.lecture_exercise_groups = self._group_exercises_by_lecture(card_rows)

    def _group_exercises_by_lecture(
        self,
        rows: Sequence[ExerciseCardRow],
    ) -> list[LectureExerciseGroup]:
        """Group exercise rows by lecture while preserving query order."""
        grouped: dict[int, LectureExerciseGroup] = {}
        for exercise, lecture in rows:
            assert lecture.id is not None
            if lecture.id not in grouped:
                grouped[lecture.id] = (lecture, [])
            grouped[lecture.id][1].append(exercise)
        return list(grouped.values())
