"""The state for the lecture-specific submissions page."""

from dataclasses import dataclass
from typing import override

import reflex as rx
import sqlalchemy
from reflex_local_auth.user import LocalUser
from sqlalchemy.orm import selectinload
from sqlmodel import Session, func, or_, select

from aitutor import routes
from aitutor.auth.protection import state_require_lecture_role
from aitutor.auth.state import SessionState
from aitutor.config import get_config
from aitutor.models import (
    BetaExercise,
    BetaExerciseResult,
    Exercise,
    ExerciseResult,
    Lecture,
    LectureRole,
    Tag,
    UserInfo,
)
from aitutor.search.query import (
    SearchFields,
    any_contains,
    any_of,
    build_search_condition,
    contains,
)
from aitutor.search.state import SearchKey, SearchMixin
from aitutor.utilities.lecture_permissions import user_may_view_lecture_submissions


@dataclass
class LectureSubmissionTableRow:
    """A row in the lecture-specific submissions table."""

    username: str
    user_id: int | None
    has_submitted: bool
    token_limit_reached: bool
    exercise_id: int | None
    exercise_title: str
    exercise_tags: list[str]
    is_beta: bool


def beta_submission_table_row(
    *,
    user: LocalUser,
    exercise: BetaExercise,
    result: BetaExerciseResult,
    token_limit: int,
) -> LectureSubmissionTableRow:
    """Map a persisted Beta AI result to the shared submissions table format."""
    return LectureSubmissionTableRow(
        username=user.username,
        user_id=user.id,
        has_submitted=result.submit_time_stamp is not None,
        token_limit_reached=result.tokens_used >= token_limit,
        exercise_id=exercise.id,
        exercise_title=exercise.title,
        exercise_tags=[tag.name for tag in exercise.tags],
        is_beta=True,
    )


class LectureSubmissionsState(SearchMixin, SessionState):
    """State for the lecture-specific submissions page."""

    current_lecture_id: int | None = None
    table_rows: list[LectureSubmissionTableRow]

    @override
    @classmethod
    def _search_fields(cls) -> SearchFields:
        username = contains(LocalUser.username)
        exercise_title = contains(Exercise.title)
        exercise_tag = any_contains(Exercise.tags, Tag.name)

        return {
            SearchKey.USER: username,
            SearchKey.EXERCISE: exercise_title,
            SearchKey.TAG: exercise_tag,
            SearchKey.FREE_TEXT: any_of(username, exercise_title, exercise_tag),
        }

    @classmethod
    def _beta_search_fields(cls) -> SearchFields:
        """The same search fields as `_search_fields`, for level exercises."""
        username = contains(LocalUser.username)
        exercise_title = contains(BetaExercise.title)
        exercise_tag = any_contains(BetaExercise.tags, Tag.name)

        return {
            SearchKey.USER: username,
            SearchKey.EXERCISE: exercise_title,
            SearchKey.TAG: exercise_tag,
            SearchKey.FREE_TEXT: any_of(username, exercise_title, exercise_tag),
        }

    @rx.event
    @state_require_lecture_role(LectureRole.TUTOR)
    def on_load(self):
        """Gets executed when the page loads."""
        self._global_load()
        self.current_lecture_id = None
        self.table_rows = []

        try:
            lecture_id = self._get_route_param_or_error("lecture_id", dtype=int)
        except Exception:
            return rx.redirect(routes.NOT_FOUND)

        if not self._user_may_view_submissions(lecture_id):
            return rx.redirect(routes.MY_LECTURES)

        with rx.session() as session:
            if session.get(Lecture, lecture_id) is None:
                return rx.redirect(routes.NOT_FOUND)

        self.current_lecture_id = lecture_id
        self.load_submissions()

    def _user_may_view_submissions(self, lecture_id: int) -> bool:
        """Return whether the current user may view submissions in the lecture."""
        if self.authenticated_user is None or self.authenticated_user.id is None:
            return False

        with rx.session() as session:
            return user_may_view_lecture_submissions(
                session,
                user_id=self.authenticated_user.id,
                global_permissions=self.global_permissions,
                lecture_id=lecture_id,
            )

    @override
    @rx.event
    @state_require_lecture_role(LectureRole.TUTOR)
    def load_filtered_data(self):
        """Implements the abstract method from SearchMixin."""
        self.load_submissions()

    def load_submissions(self):
        """Get submissions from db based on the current lecture and search values."""
        if self.current_lecture_id is None:
            self.table_rows = []
            return

        token_limit = get_config().exercise_token_limit
        with rx.session() as session:
            rows = [
                *self._load_classic_submission_rows(
                    session, self.current_lecture_id, token_limit
                ),
                *self._load_beta_submission_rows(
                    session, self.current_lecture_id, token_limit
                ),
            ]
        rows.sort(
            key=lambda row: (
                row.exercise_title.casefold(),
                row.username.casefold(),
            )
        )
        self.table_rows = rows

    def _load_classic_submission_rows(
        self, session: Session, lecture_id: int, token_limit: int
    ) -> list[LectureSubmissionTableRow]:
        """Load the Classic AI rows that match the search values."""
        # statement to load all submissions for this lecture
        stmt = (
            select(LocalUser, UserInfo, Exercise, ExerciseResult)
            .select_from(LocalUser)
            .join(UserInfo)
            .join(Exercise, sqlalchemy.sql.true())  # cartesian product
            .join(
                ExerciseResult,
                (ExerciseResult.exercise_id == Exercise.id)
                & (ExerciseResult.userinfo_id == UserInfo.id),  # type: ignore
            )
            .options(selectinload(Exercise.tags))  # type: ignore
            .where(Exercise.lecture_id == lecture_id)
            .order_by(func.lower(Exercise.title), LocalUser.username)
        )

        # filter only rows that are either submitted or hit token limit
        stmt = stmt.where(
            or_(
                ExerciseResult.submit_time_stamp != None,
                ExerciseResult.tokens_used >= token_limit,
            )
        )

        stmt = stmt.where(self._search_condition())

        # get submissions from db
        return [
            LectureSubmissionTableRow(
                username=user.username,
                user_id=user.id,
                has_submitted=result.submit_time_stamp is not None,
                exercise_id=exercise.id,
                exercise_title=exercise.title,
                exercise_tags=[tag.name for tag in exercise.tags],
                token_limit_reached=result.tokens_used >= token_limit,
                is_beta=False,
            )
            for user, _, exercise, result in session.exec(stmt).all()
        ]

    def _load_beta_submission_rows(
        self, session: Session, lecture_id: int, token_limit: int
    ) -> list[LectureSubmissionTableRow]:
        """Load the Level AI rows that match the search values."""
        beta_stmt = (
            select(LocalUser, BetaExercise, BetaExerciseResult)
            .select_from(BetaExerciseResult)
            .join(BetaExercise)
            .join(UserInfo)
            .join(LocalUser)
            .options(selectinload(BetaExercise.tags))  # type: ignore
            .where(
                BetaExercise.lecture_id == lecture_id,
                or_(
                    BetaExerciseResult.submit_time_stamp != None,
                    BetaExerciseResult.tokens_used >= token_limit,
                ),
            )
        )

        beta_stmt = beta_stmt.where(
            build_search_condition(self.search_terms, self._beta_search_fields())
        )

        return [
            beta_submission_table_row(
                user=user,
                exercise=exercise,
                result=result,
                token_limit=token_limit,
            )
            for user, exercise, result in session.exec(beta_stmt).all()
        ]
