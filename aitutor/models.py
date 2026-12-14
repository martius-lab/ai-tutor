"""Module defining database models."""
# ruff: file-ignore[UP045] -- `x | None` does not seem to work for SQLAlchemy

import hashlib
import secrets
from datetime import datetime, timedelta
from enum import IntEnum, StrEnum
from typing import Any, Optional
from zoneinfo import ZoneInfo

import pydantic
import sqlalchemy as sa
from reflex_local_auth.user import LocalUser
from sqlalchemy import ForeignKey as SAForeignKey
from sqlmodel import (
    JSON,
    CheckConstraint,
    Column,
    DateTime,
    Field,
    Relationship,
    SQLModel,
)

from aitutor.global_vars import (
    TIME_ZONE,
    VERIFICATION_TOKEN_VALIDITY,
)
from aitutor.utilities.helper_functions import to_tz_aware

# For alembic to properly work, we need to set explicit naming conventions for
# constraints.  See https://alembic.sqlalchemy.org/en/latest/naming.html
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_`%(constraint_name)s`",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
# metadata is stored separately here, so we can access it in alembic/env.py
metadata = SQLModel.metadata
metadata.naming_convention = NAMING_CONVENTION


class BannerMessageType(StrEnum):
    """
    Enum for allowed banner message types.
    """

    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"


class Language(StrEnum):
    """
    Enum for supported languages.
    """

    DE = "de"
    EN = "en"


class GlobalPermission(StrEnum):
    """
    Enum for global roles that apply across all lectures.
    """

    LECTURER = "lecturer"
    MAINTAINER = "maintainer"
    ADMIN = "admin"


class LectureRole(IntEnum):
    """
    Enum for roles a user can have inside one specific lecture.
    """

    STUDENT = 1
    TUTOR = 2
    OWNER = 3

    @classmethod
    def names(cls) -> tuple[str, ...]:
        """Return a tuple of all role name strings."""
        return tuple(role.name for role in cls)


class VerificationPurpose(StrEnum):
    """Enum for the purposes a verification token can be issued for."""

    #: Confirm that the user is in control of an email address.
    EMAIL = "email"
    #: Authorise a password reset.
    PASSWORD_RESET = "password_reset"


class ConceptState(StrEnum):
    """Learning state of a student for one Level AI concept."""

    #: The student has not worked on the concept yet.
    UNSEEN = "unseen"
    #: The student has started, but no question level is passed yet.
    EMERGING = "emerging"
    #: Basic understanding and reasoning are passed.
    SATISFACTORY = "satisfactory"
    #: Applying or comparing is passed as well.
    SECURE = "secure"


class Lecture(SQLModel, table=True):
    """Lecture model for storing lecture-specific settings."""

    id: Optional[int] = Field(default=None, primary_key=True)
    lecture_name: str = Field(nullable=False, default="", unique=True)
    lecturer_name: str = Field(nullable=False, default="")
    registration_code: str = Field(nullable=False, default="")
    lecture_information_text: str = Field(nullable=False, default="")
    check_conversation_prompt: str = Field(nullable=False, default="")
    default_prompt_id: Optional[int] = Field(default=None)

    # ORM relationships
    user_links: list[LinkUserLecture] = Relationship(
        back_populates="lecture", sa_relationship_kwargs={"passive_deletes": True}
    )
    exercises: list[Exercise] = Relationship(
        back_populates="lecture", sa_relationship_kwargs={"passive_deletes": True}
    )
    beta_exercises: list[BetaExercise] = Relationship(
        back_populates="lecture", sa_relationship_kwargs={"passive_deletes": True}
    )
    tags: list[Tag] = Relationship(
        back_populates="lecture", sa_relationship_kwargs={"passive_deletes": True}
    )


class LinkUserLecture(SQLModel, table=True):
    """
    Link table between users and lectures.

    Each row describes that one user is a member of one lecture and stores the
    lecture-specific role of that user.
    """

    lecture_id: Optional[int] = Field(
        foreign_key="lecture.id", primary_key=True, ondelete="CASCADE"
    )
    user_id: Optional[int] = Field(
        foreign_key="localuser.id", primary_key=True, ondelete="CASCADE"
    )
    role: LectureRole = Field(nullable=False)

    # ORM relationships
    lecture: Optional[Lecture] = Relationship(back_populates="user_links")
    user: Optional[LocalUser] = Relationship()


class ExerciseTagLink(SQLModel, table=True):
    """
    Link table for many-to-many relationship between Exercise and Tag.
    """

    # database relationships
    exercise_id: Optional[int] = Field(
        foreign_key="exercise.id", primary_key=True, ondelete="CASCADE"
    )
    tag_id: Optional[int] = Field(
        foreign_key="tag.id", primary_key=True, ondelete="CASCADE"
    )


class BetaExerciseTagLink(SQLModel, table=True):
    """Link table between Beta AI exercises and lecture tags."""

    beta_exercise_id: Optional[int] = Field(
        foreign_key="betaexercise.id", primary_key=True, ondelete="CASCADE"
    )
    tag_id: Optional[int] = Field(
        foreign_key="tag.id", primary_key=True, ondelete="CASCADE"
    )


class Tag(SQLModel, table=True):
    """Tag model for storing allowed tags."""

    __table_args__ = (
        sa.UniqueConstraint(
            "lecture_id",
            "name",
            name="uq_tag_lecture_id_name",
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(nullable=False)
    lecture_id: Optional[int] = Field(
        default=None, foreign_key="lecture.id", ondelete="CASCADE"
    )

    # ORM relationship
    exercises: list[Exercise] = Relationship(
        back_populates="tags", link_model=ExerciseTagLink
    )
    beta_exercises: list[BetaExercise] = Relationship(
        back_populates="tags", link_model=BetaExerciseTagLink
    )
    lecture: Optional[Lecture] = Relationship(back_populates="tags")

    def __repr__(self):
        return f"<Tag(name='{self.name}')>"


class Exercise(SQLModel, table=True):
    """Exercise model for storing exercises."""

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(nullable=False, default="")
    description: str = Field(nullable=False, default="")
    lesson_context: str = Field(nullable=False, default="")
    prompt_id: Optional[int] = Field(default=None, foreign_key="prompt.id")
    lecture_id: Optional[int] = Field(
        default=None, foreign_key="lecture.id", ondelete="CASCADE", index=True
    )
    is_hidden: bool = Field(default=False)
    deadline: Optional[datetime] = Field(
        sa_column=Column(DateTime(timezone=True), nullable=True), default=None
    )
    days_to_complete: Optional[int] = Field(default=None)

    # ORM relationship
    submissions: list[ExerciseResult] = Relationship(
        back_populates="exercise", sa_relationship_kwargs={"passive_deletes": True}
    )
    tags: list[Tag] = Relationship(
        back_populates="exercises", link_model=ExerciseTagLink
    )
    prompt: Optional[Prompt] = Relationship()
    lecture: Optional[Lecture] = Relationship(back_populates="exercises")

    @property
    def editing_period(self) -> str:
        """
        Returns a string representing the editing period based on
        the deadline and days to complete.
        """
        if self.deadline and self.days_to_complete:
            deadline = to_tz_aware(self.deadline).astimezone(ZoneInfo(TIME_ZONE))
            start = deadline - timedelta(days=self.days_to_complete)
            return f"{start.strftime('%d.%m.%Y')} -\
                {deadline.strftime('%d.%m.%Y, %H:%M %Z')}"
        else:
            return "No deadline"

    @property
    def is_started(self) -> bool:
        """
        flag wheter the exercise is started.
        It is used to show what exercise is automatically hidden
        """
        if self.deadline and self.days_to_complete:
            end = to_tz_aware(self.deadline)
            start = end - timedelta(days=self.days_to_complete)
            current_time = datetime.now(ZoneInfo(TIME_ZONE))
            return current_time > start
        # if no deadline is set, the exercise counts as started
        return True

    @property
    def deadline_exceeded(self) -> bool:
        """
        flag wheter the deadline of the exercise is over.
        """
        if self.deadline:
            deadline = to_tz_aware(self.deadline)
            return datetime.now(ZoneInfo(TIME_ZONE)) > deadline
        return False

    def __repr__(self):
        return f"<Exercise(id={self.id}, title='{self.title}')>"


class ExerciseResult(SQLModel, table=True):
    """
    ExerciseResult model for storing conversation and result of an exercise and a user.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_text: list[dict[str, Any]] = Field(sa_column=Column(JSON), default=[])
    check_passed: bool = Field(default=False)
    finished_conversation: list[dict[str, Any]] = Field(
        sa_column=Column(JSON), default=[]
    )
    submit_time_stamp: Optional[datetime] = Field(
        sa_column=Column(
            type_=DateTime(timezone=True),
        ),
        default=None,
    )
    tokens_used: int = Field(default=0)

    # database relationships
    exercise_id: int = Field(foreign_key="exercise.id", ondelete="CASCADE")
    userinfo_id: int = Field(foreign_key="userinfo.id", ondelete="CASCADE")

    # ORM relationships
    exercise: Exercise = Relationship(back_populates="submissions")
    user: UserInfo = Relationship(back_populates="exercise_results")

    def __repr__(self):
        return (
            f"<ExerciseResult(exercise_title={self.exercise.title}, "
            f"exercise_id={self.exercise_id}, "
            f"userinfo_id={self.userinfo_id})>"
        )


class BetaExercise(SQLModel, table=True):
    """
    Exercise model for the Beta AI Tutor workflow.

    Beta exercises intentionally do not reuse the regular Exercise/ExerciseResult
    tables. They are the author-facing container for generated and manually curated
    concepts, core points, and misconception hints.
    """

    __table_args__ = (
        sa.UniqueConstraint(
            "lecture_id",
            "title",
            name="uq_betaexercise_lecture_id_title",
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(nullable=False, default="")
    description: str = Field(nullable=False, default="")
    source_material_text: str = Field(nullable=False, default="")
    source_material_filename: str = Field(nullable=False, default="")
    lecture_id: int = Field(foreign_key="lecture.id", ondelete="CASCADE", index=True)
    is_hidden: bool = Field(default=False)
    deadline: Optional[datetime] = Field(
        sa_column=Column(DateTime, nullable=True), default=None
    )
    days_to_complete: Optional[int] = Field(default=None)

    # ORM relationships
    concepts: list[BetaConcept] = Relationship(
        back_populates="beta_exercise", sa_relationship_kwargs={"passive_deletes": True}
    )
    tags: list[Tag] = Relationship(
        back_populates="beta_exercises", link_model=BetaExerciseTagLink
    )
    lecture: Lecture = Relationship(back_populates="beta_exercises")

    @pydantic.computed_field
    @property
    def editing_start(self) -> Optional[datetime]:
        """Start of the editing period, or None without deadline and duration."""
        if self.deadline and self.days_to_complete:
            return self.deadline - timedelta(days=self.days_to_complete)
        return None

    @pydantic.computed_field
    @property
    def editing_period(self) -> str:
        """Editing period in the same format as ``Exercise.editing_period``."""
        if self.deadline and self.days_to_complete:
            deadline = to_tz_aware(self.deadline)
            start = deadline - timedelta(days=self.days_to_complete)
            return (
                f"{start.strftime('%d.%m.%Y')} - "
                f"{deadline.strftime('%d.%m.%Y, %H:%M %Z')}"
            )
        return ""

    @pydantic.computed_field
    @property
    def is_started(self) -> bool:
        """
        Flag whether the beta exercise is already visible according to its editing
        period. If no deadline is set, it counts as started.
        """
        if self.editing_start is None:
            return True
        return datetime.now(ZoneInfo(TIME_ZONE)) > to_tz_aware(self.editing_start)

    @pydantic.computed_field
    @property
    def deadline_exceeded(self) -> bool:
        """Flag whether the beta exercise deadline is over."""
        if self.deadline:
            deadline = to_tz_aware(self.deadline)
            return datetime.now(ZoneInfo(TIME_ZONE)) > deadline
        return False

    def __repr__(self):
        return f"<BetaExercise(id={self.id}, title='{self.title}')>"


class BetaExerciseResult(SQLModel, table=True):
    """Per-student persisted Beta AI chat state for one beta exercise.

    This intentionally does not reuse the regular ExerciseResult table. It stores
    the student-facing Beta AI conversation independently from later didactic
    trace logs, student concept state, and completion logic.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_text: list[dict[str, Any]] = Field(sa_column=Column(JSON), default=[])
    finished_conversation: list[dict[str, Any]] = Field(
        sa_column=Column(JSON), default=[]
    )
    completion_unlocked: bool = Field(default=False)
    analysis_allowed: bool = Field(default=True)
    completed_at: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )
    submit_time_stamp: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )
    tokens_used: int = Field(default=0)
    started_at: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )
    updated_at: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )

    # database relationships
    beta_exercise_id: int = Field(foreign_key="betaexercise.id", ondelete="CASCADE")
    userinfo_id: int = Field(foreign_key="userinfo.id", ondelete="CASCADE")

    # ORM relationships
    beta_exercise: BetaExercise = Relationship()
    userinfo: UserInfo = Relationship()

    def __repr__(self):
        return (
            f"<BetaExerciseResult(beta_exercise_id={self.beta_exercise_id}, "
            f"userinfo_id={self.userinfo_id})>"
        )


class BetaExerciseTraceLog(SQLModel, table=True):
    """Replayable didactic trace for one Beta AI chat turn.

    Each row represents one student answer and the resulting diagnosis, policy
    decision, tutor turn, and state snapshot. BetaExerciseResult remains the
    conversation-level container; this table stores append-only per-turn audit
    events so traces can be queried and evaluated without growing JSON blobs.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    beta_exercise_result_id: int = Field(
        foreign_key="betaexerciseresult.id", ondelete="CASCADE", index=True
    )
    beta_exercise_id: int = Field(
        foreign_key="betaexercise.id", ondelete="CASCADE", index=True
    )
    userinfo_id: int = Field(foreign_key="userinfo.id", ondelete="CASCADE", index=True)
    beta_concept_id: Optional[int] = Field(
        default=None, foreign_key="betaconcept.id", ondelete="SET NULL", index=True
    )
    turn_index: int = Field(default=0, index=True)
    concept_label: str = Field(nullable=False, default="")
    student_answer: str = Field(nullable=False, default="")
    final_pattern: str = Field(nullable=False, default="")
    selected_action: str = Field(nullable=False, default="")
    selected_rule_id: str = Field(nullable=False, default="")
    question_level: str = Field(nullable=False, default="")
    trace_entry: dict[str, Any] = Field(sa_column=Column(JSON), default={})
    created_at: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )

    def __repr__(self):
        return (
            f"<BetaExerciseTraceLog(beta_exercise_result_id="
            f"{self.beta_exercise_result_id}, turn_index={self.turn_index})>"
        )


class BetaStudentConceptState(SQLModel, table=True):
    """Minimal per-student state for one Beta AI concept.

    The state is deliberately heuristic and transparent. It is updated from the
    structured diagnosis pattern and policy action, not directly by free-form LLM
    text.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    userinfo_id: int = Field(foreign_key="userinfo.id", ondelete="CASCADE")
    beta_exercise_id: int = Field(foreign_key="betaexercise.id", ondelete="CASCADE")
    beta_concept_id: int = Field(foreign_key="betaconcept.id", ondelete="CASCADE")
    state: ConceptState = Field(default=ConceptState.UNSEEN)
    attempts_total: int = Field(default=0)
    successful_attempts: int = Field(default=0)
    misconception_hits: int = Field(default=0)
    covered_core_point_ids: list[int] = Field(sa_column=Column(JSON), default=[])
    missing_core_point_ids: list[int] = Field(sa_column=Column(JSON), default=[])
    evidence_by_core_point: dict[str, Any] = Field(sa_column=Column(JSON), default={})
    level_status: dict[str, Any] = Field(sa_column=Column(JSON), default={})
    level_evidence: dict[str, Any] = Field(sa_column=Column(JSON), default={})
    active_misconceptions: list[dict[str, Any]] = Field(
        sa_column=Column(JSON), default=[]
    )
    resolved_misconceptions: list[dict[str, Any]] = Field(
        sa_column=Column(JSON), default=[]
    )
    last_diagnosis_pattern: str = Field(nullable=False, default="")
    last_policy_action: str = Field(nullable=False, default="")
    updated_at: Optional[datetime] = Field(
        sa_column=Column(type_=DateTime(timezone=True)), default=None
    )

    def __repr__(self):
        return (
            f"<BetaStudentConceptState(userinfo_id={self.userinfo_id}, "
            f"beta_concept_id={self.beta_concept_id}, state='{self.state}')>"
        )


class BetaConcept(SQLModel, table=True):
    """
    Concept generated or curated for a Beta AI Tutor exercise.

    A concept is the didactic unit that later drives diagnosis, policy decisions,
    student state, and audit logs.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    beta_exercise_id: int = Field(foreign_key="betaexercise.id", ondelete="CASCADE")
    label: str = Field(nullable=False, default="")
    description: str = Field(nullable=False, default="")
    order_index: int = Field(default=0)

    # ORM relationships
    beta_exercise: BetaExercise = Relationship(back_populates="concepts")
    core_points: list[BetaCorePoint] = Relationship(
        back_populates="beta_concept", sa_relationship_kwargs={"passive_deletes": True}
    )
    misconceptions: list[BetaMisconception] = Relationship(
        back_populates="beta_concept", sa_relationship_kwargs={"passive_deletes": True}
    )

    def __repr__(self):
        return f"<BetaConcept(id={self.id}, label='{self.label}')>"


class BetaCorePoint(SQLModel, table=True):
    """Expected core point that should be covered for a beta concept."""

    id: Optional[int] = Field(default=None, primary_key=True)
    beta_concept_id: int = Field(foreign_key="betaconcept.id", ondelete="CASCADE")
    text: str = Field(nullable=False, default="")
    order_index: int = Field(default=0)

    # ORM relationships
    beta_concept: BetaConcept = Relationship(back_populates="core_points")

    def __repr__(self):
        return f"<BetaCorePoint(id={self.id}, beta_concept_id={self.beta_concept_id})>"


class BetaMisconception(SQLModel, table=True):
    """Misconception hint associated with a beta concept."""

    id: Optional[int] = Field(default=None, primary_key=True)
    beta_concept_id: int = Field(foreign_key="betaconcept.id", ondelete="CASCADE")
    label: str = Field(nullable=False, default="")
    order_index: int = Field(default=0)

    # ORM relationships
    beta_concept: BetaConcept = Relationship(back_populates="misconceptions")

    def __repr__(self):
        return (
            f"<BetaMisconception(id={self.id}, beta_concept_id={self.beta_concept_id})>"
        )


class UserInfo(SQLModel, table=True):
    """
    Adds more attributes to a user than just name and password.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="localuser.id", ondelete="CASCADE")
    email: str
    language: Language = Field(default=Language.EN)
    #: Whether the address in :attr:`email` has been confirmed by the user.
    #: Once true, it must never be set back to false for a user, otherwise the account
    #: might accidentally be cleaned up!
    verified: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
        default_factory=lambda: datetime.now(ZoneInfo(TIME_ZONE)),
    )
    #: Time of the last successful login.  NULL until first login.
    last_login_at: Optional[datetime] = Field(
        sa_column=Column(DateTime(timezone=True), nullable=True),
        default=None,
    )

    # ORM relationship
    exercise_results: list[ExerciseResult] = Relationship(
        back_populates="user", sa_relationship_kwargs={"passive_deletes": True}
    )
    local_user: LocalUser = Relationship()


class Permission(SQLModel, table=True):
    """
    Table for storing user permissions/global roles.
    """

    user_id: int = Field(
        foreign_key="localuser.id",
        primary_key=True,
        nullable=False,
        ondelete="CASCADE",
        index=True,
    )
    permission: GlobalPermission = Field(primary_key=True)


class Config(SQLModel, table=True):
    """
    Table for storing global configuration settings.
    """

    # make sure there is only one row in the table
    __table_args__ = (CheckConstraint("id = 1", name="only_one_row"),)

    id: Optional[int] = Field(default=1, primary_key=True)

    #: Name of the AI model used for the exercise conversations.  Which models are
    #: available depends on the used provider.
    response_ai_model: str
    #: Name of the AI model used by Level AI for concept generation, diagnosis,
    #: and tutor responses. Available models depend on the provider.
    #: The server default fills existing config rows when the column is added.
    level_ai_model: str = Field(sa_column_kwargs={"server_default": "gpt-4.1"})
    #: Name of the AI model used for checking conversations.  Which models are available
    #: depends on the used provider.
    check_ai_model: str
    #: Short text explaining how to use the AI Tutor.  Displayed on the home page.
    how_to_use_text: str
    #: Short text with general information about AI Tutor.  Displayed on the home page.
    general_information_text: str
    #: Text shown on the "Impressum" page.
    impressum_text: str
    #: Registration code required for registering a new user account.
    registration_code: str
    #: Maximum number of tokens a user can spend on a single exercise.  Once the limit
    #: is reached, no more messages or checks are allowed.
    exercise_token_limit: int
    #: Message of the info banner displayed above all pages.
    banner_message: str = Field(default="")
    #: Type of the info banner displayed above all pages.  Affects the color scheme.
    banner_message_type: BannerMessageType = Field(default=BannerMessageType.INFO)
    #: Whether to show the info banner or not.
    banner_is_open: bool = Field(default=False)
    #: Comma-separated list of email domains that are allowed to register an
    #: account.  If empty, all domains are allowed.
    allowed_email_domains: str = Field(
        default="", sa_column_kwargs={"server_default": ""}
    )

    def __repr__(self):
        return f"<Config(id={self.id})>"


class Prompt(SQLModel, table=True):
    """
    Table for storing prompt templates.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(nullable=False)
    prompt_template: str = Field(nullable=False, default="")
    is_default_prompt: bool = Field(default=False)
    lecture_id: Optional[int] = Field(
        default=None, foreign_key="lecture.id", ondelete="CASCADE", index=True
    )

    def __repr__(self):
        return f"<Prompt(name='{self.name}')>"


class Report(SQLModel, table=True):
    """
    Represents a report submitted for a particular exercise.

    Attributes:
        id: Primary key of the report.
        exercise_id: Foreign key referencing the associated Alpha Exercise
        (nullable if exercise deleted or this is a Beta AI report).
        beta_exercise_id: Foreign key referencing the associated Beta AI exercise
        (nullable if exercise deleted or this is an Alpha report).
        exercise_type: Stable source marker used even after an exercise is deleted.
        lecture_id: Foreign key referencing the lecture the report belongs to
        (kept if exercise is deleted; cascades if lecture is deleted).
        userinfo_id: Foreign key referencing the user who submitted the report.
        report_text: The text content of the report.
        looked_at: Flag indicating whether the report has been viewed by a tutor.
        conversation_snapshot: Snapshot of the conversation at report submission time.
        exercise: Relationship to the associated Alpha Exercise (may be None).
        beta_exercise: Relationship to the associated Beta AI exercise (may be None).
        user: Relationship to the user who submitted the report.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    exercise_id: Optional[int] = Field(
        default=None,
        sa_column=Column(
            "exercise_id",
            sa.Integer,
            SAForeignKey(
                "exercise.id", ondelete="SET NULL", name="fk_report_exercise_id"
            ),
            nullable=True,
        ),
    )
    beta_exercise_id: Optional[int] = Field(
        default=None,
        sa_column=Column(
            "beta_exercise_id",
            sa.Integer,
            SAForeignKey(
                "betaexercise.id",
                ondelete="SET NULL",
                name="fk_report_beta_exercise_id",
            ),
            nullable=True,
        ),
    )
    # The server default fills existing reports when the column is added.
    exercise_type: str = Field(
        default="alpha", nullable=False, sa_column_kwargs={"server_default": "alpha"}
    )
    lecture_id: Optional[int] = Field(
        default=None,
        sa_column=Column(
            "lecture_id",
            sa.Integer,
            SAForeignKey(
                "lecture.id",
                ondelete="CASCADE",
                name="fk_report_lecture_id_lecture",
            ),
            nullable=True,
            index=True,
        ),
    )
    userinfo_id: int = Field(
        foreign_key="userinfo.id", nullable=False, ondelete="CASCADE"
    )
    report_text: str
    looked_at: bool = Field(default=False)
    conversation_snapshot: list[dict[str, Any]] = Field(
        sa_column=Column(JSON), default=[]
    )

    exercise: Optional[Exercise] = Relationship()
    beta_exercise: Optional[BetaExercise] = Relationship()
    userinfo: UserInfo = Relationship()


class LecturerRegistrationToken(SQLModel, table=True):
    """
    Registration tokens for lecturers.

    With this token, a user can register an account that directly has the lecturer
    permission.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    token: str = Field(nullable=False, unique=True)
    created_by: int = Field(
        foreign_key="localuser.id", nullable=False, ondelete="CASCADE"
    )
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
        default_factory=lambda: datetime.now(ZoneInfo(TIME_ZONE)),
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )

    @pydantic.computed_field
    @property
    def is_expired(self) -> bool:
        """Check if the token is expired."""
        # For comparison, both datetimes need to be timezone-aware.  Since sqlite
        # doesn't store the time zone, we need to set it explicitly here.  On postgres,
        # the time zone is stored, so this is not necessary, but it shouldn't hurt
        # either.
        return datetime.now(ZoneInfo(TIME_ZONE)) > self.expires_at.astimezone(
            ZoneInfo(TIME_ZONE)
        )


class VerificationToken(SQLModel, table=True):
    """
    One-time tokens that are sent to a user by email.

    Used to verify that a user is in control of an email address and, later on, to
    authorise a password reset (see :class:`VerificationPurpose`).

    Only the hash of the token is stored, so a leak of the database does not hand out
    account access.  There is at most one token per user and purpose; re-sending a
    verification mail overwrites the existing row.
    """

    __table_args__ = (
        sa.UniqueConstraint(
            "user_id",
            "purpose",
            name="uq_verificationtoken_user_id_purpose",
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(
        foreign_key="localuser.id", nullable=False, ondelete="CASCADE", index=True
    )
    purpose: VerificationPurpose = Field(nullable=False)
    #: The address the token is sent to.  For ``VerificationPurpose.EMAIL`` this is
    #: also the address that is claimed, which is not necessarily the one currently
    #: stored in ``UserInfo.email``.
    email: str = Field(nullable=False)
    #: Hash of the actual token (see :meth:`hash_token`).
    token_hash: str = Field(nullable=False, unique=True, index=True)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
        default_factory=lambda: datetime.now(ZoneInfo(TIME_ZONE)),
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
        default_factory=lambda: (
            datetime.now(ZoneInfo(TIME_ZONE)) + VERIFICATION_TOKEN_VALIDITY
        ),
    )
    #: Time the mail containing this token was sent last.  Used to enforce a cooldown
    #: on re-sending.
    last_sent_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
        default_factory=lambda: datetime.now(ZoneInfo(TIME_ZONE)),
    )
    #: Time the token was used, NULL as long as it is unused.  Used tokens are
    #: kept until they expire, so that redeeming one again is idempotent (mail
    #: gateways tend to open links before the user does).
    used_at: Optional[datetime] = Field(
        sa_column=Column(DateTime(timezone=True), nullable=True),
        default=None,
    )

    @staticmethod
    def generate_token() -> str:
        """Generate a new random token.  Only the caller ever sees the clear text."""
        num_bytes = 32
        return secrets.token_urlsafe(num_bytes)

    @staticmethod
    def hash_token(token: str) -> str:
        """Hash a token for storage in / lookup from the database."""
        # Using fast SHA256 here.  The token has enough entropy to be reasonably safe
        # against brute force.
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    @pydantic.computed_field
    @property
    def is_expired(self) -> bool:
        """Check if the token is expired."""
        # For comparison, both datetimes need to be timezone-aware.  Since sqlite
        # doesn't store the time zone, we need to set it explicitly here.  On postgres,
        # the time zone is stored, so this is not necessary, but it shouldn't hurt
        # either.
        return datetime.now(ZoneInfo(TIME_ZONE)) > self.expires_at.astimezone(
            ZoneInfo(TIME_ZONE)
        )
