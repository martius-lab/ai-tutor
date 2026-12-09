"""State for the lecture overview page."""

import reflex as rx

from aitutor import routes
from aitutor.auth.protection import state_require_lecture_role
from aitutor.auth.state import SessionState
from aitutor.models import Lecture, LectureRole
from aitutor.pages.home.state import ExerciseProgressMixin, load_exercise_cards
from aitutor.utilities.lecture_permissions import user_may_view_lecture


class LectureOverviewState(ExerciseProgressMixin, SessionState):
    """State for one lecture-specific overview page."""

    current_lecture_id: int | None = None
    lecture_name: str = ""
    lecturer_name: str = ""
    lecture_information_text: str = ""

    @rx.event
    @state_require_lecture_role(LectureRole.STUDENT)
    def on_load(self):
        """Initialize the lecture overview state when the page loads."""
        self._global_load()
        self._reset_lecture_state()

        try:
            lecture_id = self._get_route_param_or_error("lecture_id", dtype=int)
        except KeyError, ValueError, TypeError:
            return rx.redirect(routes.NOT_FOUND)

        if not self._user_may_view_lecture(lecture_id):
            return rx.redirect(routes.MY_LECTURES)

        with rx.session() as session:
            lecture = session.get(Lecture, lecture_id)
            if lecture is None:
                return rx.redirect(routes.NOT_FOUND)
            self._apply_lecture_to_state(lecture)

        self._load_lecture_exercises()

    def _reset_lecture_state(self) -> None:
        """Reset all page-local state values."""
        self.current_lecture_id = None
        self.lecture_name = ""
        self.lecturer_name = ""
        self.lecture_information_text = ""
        self.exercise_cards = []

    def _apply_lecture_to_state(self, lecture: Lecture) -> None:
        """Copy the loaded lecture into state variables for rendering."""
        self.current_lecture_id = lecture.id
        self.lecture_name = lecture.lecture_name
        self.lecturer_name = lecture.lecturer_name
        self.lecture_information_text = lecture.lecture_information_text

    def _load_lecture_exercises(self) -> None:
        """Load visible, started exercises for the selected lecture and current user."""
        if self.current_lecture_id is None:
            self.exercise_cards = []
            return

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
                lecture_id=self.current_lecture_id,
            )
        self.exercise_cards = [exercise for exercise, _ in card_rows]

    def _user_may_view_lecture(self, lecture_id: int) -> bool:
        """Check whether the current user may open this lecture."""
        if self.authenticated_user is None or self.authenticated_user.id is None:
            return False

        with rx.session() as session:
            return user_may_view_lecture(
                session,
                user_id=self.authenticated_user.id,
                global_permissions=self.global_permissions,
                lecture_id=lecture_id,
            )
