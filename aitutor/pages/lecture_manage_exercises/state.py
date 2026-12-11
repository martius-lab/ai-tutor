"""The state for the manage exercises page."""

import asyncio
import io
import json
from datetime import datetime
from enum import Enum
from typing import override
from zoneinfo import ZoneInfo

import jsonschema
import pdfplumber
import reflex as rx
from sqlalchemy.orm import selectinload
from sqlmodel import func, or_, select

import aitutor.global_vars as gv
from aitutor import routes
from aitutor.auth.protection import state_require_lecture_role
from aitutor.auth.state import SessionState
from aitutor.config import get_exercises_json_schema
from aitutor.language_state import BackendTranslations as BT
from aitutor.models import (
    BetaExercise,
    BetaExerciseTagLink,
    Exercise,
    ExerciseTagLink,
    Lecture,
    LectureRole,
    Prompt,
    Tag,
)
from aitutor.search.query import (
    SearchFields,
    any_contains,
    any_of,
    build_search_condition,
    contains,
)
from aitutor.search.state import SearchKey, SearchMixin
from aitutor.utilities.helper_functions import to_tz_aware
from aitutor.utilities.lecture_permissions import user_may_manage_lecture_exercises

LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS = {
    "title": 500,
    "description": 10_000,
    "lesson_context": 100_000,
    "days_to_complete": 4,
    "tag_name": 100,
}

LESSON_CONTEXT_PDF_MAX_SIZE = 50 * 1024 * 1024  # 50 MB


class DialogMode(Enum):
    """Enum for the mode of the add/edit function."""

    ADD = "add"
    EDIT = "edit"


def _format_validation_error(e: jsonschema.ValidationError) -> str:
    """Render a schema violation as a short, located message."""
    location = e.json_path if e.json_path != "$" else "document"
    if e.validator == "required":
        return f"{location}: {e.message}"
    return f"{location} violates constraint {e.validator}={e.validator_value}."


def _import_exercises(lecture_id: int, file_content: bytes):
    """
    Import exercises from a JSON file.
    In case of name conflicts for prompts, the following rules apply:
    - If a prompt with the same name and content exists, it is reused.
    - If a prompt with the same name but different content exists, the imported
      prompt is renamed
    - If a prompt does not exist, it is created
    """
    try:
        data = json.loads(file_content.decode("utf-8"))
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON file.") from None

    # Validate JSON against schema
    schema = get_exercises_json_schema()
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as e:
        msg = f"Invalid data format: {_format_validation_error(e)}"
        raise ValueError(msg) from None

    prompt_templates = data.get("prompt_templates", {})
    exercises_list = data["exercises"]

    with rx.session() as session:
        # --- 2. Process Prompts ---
        # Map original names from JSON to actual DB IDs
        prompt_name_to_id = {}

        # store (old_name, new_name) tuples for renamed prompts
        prompt_renames: list[tuple[str, str]] = []

        # names of newly added prompts
        new_prompts: list[str] = []

        for p_name, p_template in prompt_templates.items():
            existing_prompt = session.exec(
                select(Prompt).where(
                    Prompt.name == p_name,
                    or_(
                        Prompt.lecture_id == None,
                        Prompt.lecture_id == lecture_id,
                    ),
                )
            ).first()

            if existing_prompt:
                if existing_prompt.prompt_template == p_template:
                    # Exact match: reuse existing ID
                    prompt_name_to_id[p_name] = existing_prompt.id
                else:
                    # Name taken but content differs: Rename imported prompt
                    new_name = p_name
                    counter = 1
                    while session.exec(
                        select(Prompt).where(
                            Prompt.name == new_name,
                            or_(
                                Prompt.lecture_id == None,
                                Prompt.lecture_id == lecture_id,
                            ),
                        )
                    ).first():
                        new_name = f"{p_name} (imported {counter})"
                        counter += 1

                    new_prompt = Prompt(
                        name=new_name,
                        prompt_template=p_template,
                        lecture_id=lecture_id,
                    )
                    session.add(new_prompt)
                    session.flush()  # Flush to get the ID
                    prompt_name_to_id[p_name] = new_prompt.id
                    prompt_renames.append((p_name, new_name))
            else:
                # New prompt
                new_prompt = Prompt(
                    name=p_name,
                    prompt_template=p_template,
                    lecture_id=lecture_id,
                )
                session.add(new_prompt)
                session.flush()
                prompt_name_to_id[p_name] = new_prompt.id
                new_prompts.append(p_name)

        # --- 3. Process Exercises ---
        for ex_data in exercises_list:
            # Handle Title Duplicates
            title = ex_data["title"]
            original_title = title
            counter = 1
            while session.exec(
                select(Exercise).where(
                    Exercise.title == title,
                    Exercise.lecture_id == lecture_id,
                )
            ).first():
                title = f"{original_title} (imported {counter})"
                counter += 1

            # Handle Tags (Get or Create)
            tags = []
            for tag_name in ex_data.get("tags", []):
                tag = session.exec(
                    select(Tag).where(
                        Tag.name == tag_name,
                        Tag.lecture_id == lecture_id,
                    )
                ).first()
                if not tag:
                    tag = Tag(
                        name=tag_name,
                        lecture_id=lecture_id,
                    )
                    session.add(tag)
                    session.flush()
                tags.append(tag)

            # Resolve Prompt ID
            prompt_name = ex_data.get("prompt_name")
            if prompt_name:
                prompt_id = prompt_name_to_id.get(ex_data.get("prompt_name"))
                if prompt_id is None:
                    raise ValueError(
                        f"Prompt '{ex_data.get('prompt_name')}' not found for "
                        "exercise '{title}'."
                    )
            else:
                default_prompt_id = session.exec(
                    select(Lecture.default_prompt_id).where(Lecture.id == lecture_id)
                ).one()
                if default_prompt_id is None:
                    raise RuntimeError(
                        f"No prompt specified for exercise '{title}', and lecture "
                        "has no default prompt.  Set a default prompt or specify a "
                        "prompt in the import file."
                    )
                prompt_id = default_prompt_id

            # Parse deadline
            deadline_str = ex_data["deadline"]
            deadline_dt = (
                to_tz_aware(datetime.fromisoformat(deadline_str)).astimezone(
                    ZoneInfo(gv.TIME_ZONE)
                )
                if deadline_str
                else None
            )

            # Create Exercise
            new_exercise = Exercise(
                title=title,
                description=ex_data["description"],
                lesson_context=ex_data["lesson_context"],
                prompt_id=prompt_id,
                lecture_id=lecture_id,
                is_hidden=ex_data["is_hidden"],
                deadline=deadline_dt,
                days_to_complete=ex_data["days_to_complete"],
                tags=tags,
            )
            session.add(new_exercise)

        session.commit()

    return len(exercises_list), new_prompts, prompt_renames


class LectureManageExercisesState(SearchMixin, SessionState):
    """State for managing exercises belonging to one lecture."""

    # Flags to control if dialogs are open.  They are needed as a workaround due to a
    # bug with Reflex dialogs, see
    # https://github.com/reflex-dev/reflex/issues/4221#issuecomment-2430197475
    add_exercise_dialog_is_open: bool = False
    edit_exercise_dialog_is_open: bool = False
    current_lecture_id: int | None = None
    current_default_prompt_id: int | None = None

    exercises: list[Exercise] = []
    beta_exercises: list[BetaExercise] = []
    tag_list: list[Tag] = []
    tag_names: list[str] = []

    # ID, title and description of the exercise being edited.
    # Must be cleared when adding a _new_exercise!
    edited_exercise_id: int | None = None
    edited_exercise_title: str = ""
    edited_exercise_description: str = ""

    #: List to store selected tags temporarily
    selected_tags: list[str] = []
    #: the lesson context from the form
    lesson_context: str = ""
    #: name of the extracted PDF
    lesson_file_name: str = ""
    #: the currently selected prompt id
    current_prompt_id: str = ""
    #: the prompt templates
    prompts: list[Prompt] = []
    #: Flag to control if lesson material is being extracted
    extracting_lesson_material: bool = False
    #: Flag to control if the current exercise is hidden
    current_hidden_state: bool = False
    #: the current deadline
    current_deadline: str = ""
    #: days to complete the exercise
    current_days_to_complete: str = ""
    #: flag to control if the exercise should have a deadline
    use_deadline: bool = True

    # These dictionarys are needed because reflex does not accept propertys like
    # exercise.is_started or exercise.editing_period in the components.
    # So this is a workaround.  Level AI exercises expose these values as computed
    # fields instead.
    #: dictionary to store editing periods for exercises. Key is exercise id.
    editing_periods: dict[int, str] = {}
    #: dictionary to store which exercises are started. Key is exercise id.
    exercise_is_started: dict[int, bool] = {}
    #: dictionary to store which exercises are selected. Key is exercise id.
    exercise_is_selected: dict[int, bool] = {}

    @override
    @classmethod
    def _search_fields(cls) -> SearchFields:
        exercise_title = contains(Exercise.title)
        exercise_description = contains(Exercise.description)
        exercise_tag = any_contains(Exercise.tags, Tag.name)

        return {
            SearchKey.EXERCISE: exercise_title,
            SearchKey.TAG: exercise_tag,
            SearchKey.DESCRIPTION: exercise_description,
            SearchKey.FREE_TEXT: any_of(
                exercise_title, exercise_description, exercise_tag
            ),
        }

    @classmethod
    def _beta_search_fields(cls) -> SearchFields:
        """The same search fields as `_search_fields`, for level exercises."""
        exercise_title = contains(BetaExercise.title)
        exercise_description = contains(BetaExercise.description)
        exercise_tag = any_contains(BetaExercise.tags, Tag.name)

        return {
            SearchKey.EXERCISE: exercise_title,
            SearchKey.TAG: exercise_tag,
            SearchKey.DESCRIPTION: exercise_description,
            SearchKey.FREE_TEXT: any_of(
                exercise_title, exercise_description, exercise_tag
            ),
        }

    @rx.event
    def add_to_selected_tags(self, tag: str):
        """Add the tag to the selected tags list."""
        if tag and tag not in self.selected_tags:
            self.selected_tags.append(tag)

    @rx.event
    def set_lesson_context(self, context: str):
        """Set the lesson context."""
        self.lesson_context = context[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["lesson_context"]
        ]

    @rx.event
    def set_current_prompt_id(self, prompt_id: str):
        """Set the current prompt id."""
        self.current_prompt_id = prompt_id

    @rx.event
    def set_current_hidden_state(self, hidden: bool):
        """Set the current hidden state."""
        self.current_hidden_state = hidden

    @rx.event
    def set_current_deadline(self, deadline: str):
        """Set the current deadline."""
        self.current_deadline = deadline

    @rx.event
    def set_current_days_to_complete(self, days: str):
        """Set the current days to complete."""
        self.current_days_to_complete = days[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["days_to_complete"]
        ]

    @rx.event
    def set_use_deadline(self, use: bool):
        """Set the use_deadline flag."""
        self.use_deadline = use

    @rx.event
    def set_all_exercises_selected(self, is_selected: bool):
        """Set all exercises as selected or unselected."""
        for exercise in self.exercises:
            self.exercise_is_selected[exercise.id] = is_selected  # type: ignore

    @rx.event
    def set_exercise_is_selected(self, exercise_id: int | None, is_selected: bool):
        """Set the exercise_is_selected flag."""
        self.exercise_is_selected[exercise_id] = is_selected  # type: ignore

    @rx.event
    @state_require_lecture_role(LectureRole.OWNER)
    def on_load(self):
        """Initialize the state"""
        self._global_load()
        self.current_lecture_id = None

        try:
            lecture_id = self._get_route_param_or_error("lecture_id", dtype=int)
        except Exception:
            return rx.redirect(routes.NOT_FOUND)

        if not self._user_may_manage_lecture(lecture_id):
            return rx.redirect(routes.MY_LECTURES)

        with rx.session() as session:
            lecture = session.get(Lecture, lecture_id)
            if lecture is None:
                return rx.redirect(routes.NOT_FOUND)
            self.current_default_prompt_id = lecture.default_prompt_id

        self.current_lecture_id = lecture_id
        with rx.session() as session:
            # Sort prompts at database level: default first, then by name
            self.prompts = (
                list(
                    session.exec(
                        select(Prompt)
                        .where(
                            or_(
                                Prompt.lecture_id == None,
                                Prompt.lecture_id == lecture_id,
                            )
                        )
                        .order_by(
                            Prompt.is_default_prompt.desc(),  # type: ignore
                            Prompt.lecture_id.is_not(None).desc(),  # type: ignore
                            func.lower(Prompt.name),  # type: ignore
                            Prompt.id,  # type: ignore
                        )
                    ).all()
                )
                or []
            )
        self.load_tags()
        self.load_exercises()
        self.extracting_lesson_material = False

    def _user_may_manage_lecture(self, lecture_id: int) -> bool:
        """Return whether the current user may manage exercises in the lecture."""
        if self.authenticated_user is None or self.authenticated_user.id is None:
            return False

        with rx.session() as session:
            return user_may_manage_lecture_exercises(
                session,
                user_id=self.authenticated_user.id,
                global_permissions=self.global_permissions,
                lecture_id=lecture_id,
            )

    @rx.var
    def selectable_tags(self) -> list[str]:
        """Return the list of tags that can be selected (not already selected)."""
        return [tag for tag in self.tag_names if tag not in self.selected_tags]

    @rx.var
    def selected_exercises_num(self) -> str:
        """Return the number of selected exercises."""
        return str(sum(self.exercise_is_selected.values()))

    @rx.var
    def all_exercises_selected(self) -> bool:
        """Return True if all exercises are selected."""
        return len(self.exercise_is_selected) > 0 and all(
            self.exercise_is_selected.values()
        )

    @rx.var
    def something_is_selected(self) -> bool:
        """Return True if at least one exercise is selected."""
        return any(self.exercise_is_selected.values())

    @rx.var
    def get_current_prompt_template(self) -> str:
        """Return the prompt template for the currently selected prompt id."""
        for prompt in self.prompts:
            if str(prompt.id) == self.current_prompt_id:
                return prompt.prompt_template
        return "prompt selection error!"

    def get_current_prompt_id(self) -> int | None:
        """Return the currently selected prompt id."""
        try:
            return int(self.current_prompt_id)
        except ValueError:
            return None

    def _lecture_exercise_title_conflicts_with_db(
        self, *, title: str, ignore_id: int | None = None
    ) -> bool:
        """Return whether a title conflicts with exercises in this lecture.

        Args:
            title: The title to check for conflicts.
            ignore_id: If set, exclude the exercise with this ID from the check (use
                when editing an existing exercise).
        """
        if self.current_lecture_id is None:
            return False

        query = select(Exercise.id).where(
            Exercise.lecture_id == self.current_lecture_id,
            Exercise.title == title,
        )
        if ignore_id is not None:
            query = query.where(Exercise.id != ignore_id)

        with rx.session() as session:
            return session.exec(query).first() is not None

    @rx.event
    def delete_selected_exercises(self):
        """Delete all selected exercises."""
        ids_to_delete = [
            exercise_id
            for exercise_id, is_selected in self.exercise_is_selected.items()
            if is_selected
        ]
        for exercise_id in ids_to_delete:
            self.delete_exercise(exercise_id)

        yield rx.toast.success(
            BT.selected_exercises_deleted(self.language),
            duration=2500,
            position="bottom-center",
            invert=True,
        )

    @rx.event
    def export_selected_exercises(self):
        """Export all selected exercises as JSON string."""
        exercises_to_export = [
            exercise
            for exercise in self.exercises
            if self.exercise_is_selected[exercise.id]  # type: ignore
        ]
        exercises_dicts = []
        for ex in exercises_to_export:
            exercises_dicts.append(
                {
                    "title": ex.title,
                    "description": ex.description,
                    "lesson_context": ex.lesson_context,
                    "prompt_name": (
                        ex.prompt.name if ex.prompt else "prompt not found error!"
                    ),
                    "is_hidden": ex.is_hidden,
                    "deadline": to_tz_aware(ex.deadline)
                    .astimezone(ZoneInfo(gv.TIME_ZONE))
                    .isoformat()
                    if ex.deadline
                    else None,
                    "days_to_complete": ex.days_to_complete,
                    "tags": [tag.name for tag in ex.tags],
                }
            )

        json_data = json.dumps(
            {
                "prompt_templates": {
                    prompt.name: prompt.prompt_template for prompt in self.prompts
                },
                "exercises": exercises_dicts,
            },
            indent=4,
        )
        timestamp = datetime.now(tz=ZoneInfo(gv.TIME_ZONE)).date().isoformat()

        return rx.download(
            data=json_data, filename=f"aitutor-exercises-{timestamp}.json"
        )

    @staticmethod
    def _extract_pdf_text(pdf_data: bytes, max_chars: int) -> str:
        """Extract the text of a PDF, with line breaks and repeated spaces collapsed.

        Stops reading further pages once ``max_chars`` characters are collected, since
        the rest would be truncated anyway.
        """

        parts: list[str] = []
        length = 0
        with pdfplumber.open(io.BytesIO(pdf_data)) as pdf:
            for page in pdf.pages:
                page_text = " ".join(page.extract_text().split())
                if not page_text:
                    continue  # e.g. an empty or scanned page
                parts.append(page_text)
                length += len(page_text) + 1  # + 1 for the joining space
                if length >= max_chars:
                    break  # the rest would be truncated anyway
        return " ".join(parts)

    @rx.event
    async def extract_lesson_material(self, files: list[rx.UploadFile]):
        """Extract the text of the uploaded PDFs and append it to the lesson context."""
        max_length = LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["lesson_context"]
        self.extracting_lesson_material = True
        yield
        try:
            for file in files:
                remaining = max_length - len(self.lesson_context)
                text = await asyncio.to_thread(
                    self._extract_pdf_text, await file.read(), remaining
                )
                new_lesson_context = (
                    self.lesson_context
                    + "\n\n―――――――――――――――――――――――――――――――――\n"
                    + text
                    + "\n―――――――――――――――――――――――――――――――――\n\n"
                )
                self.set_lesson_context(new_lesson_context)  # truncates to max_length
                if len(new_lesson_context) > max_length:
                    yield rx.toast.warning(
                        BT.lesson_context_pdf_truncated_warning_message(
                            self.language, max_length
                        ),
                        duration=10000,
                        position="bottom-center",
                        invert=True,
                    )
                self.lesson_file_name = file.name or "<unnamed file>"
        except Exception:
            yield rx.toast.error(
                BT.lesson_context_pdf_extraction_failed(self.language),
                duration=10000,
                position="bottom-center",
                invert=True,
            )
        finally:
            self.extracting_lesson_material = False

    @rx.event
    async def import_exercises(self, files: list[rx.UploadFile]):
        """
        Import exercises from a JSON file.
        In case of name conflicts for prompts, the following rules apply:
        - If a prompt with the same name and content exists, it is reused.
        - If a prompt with the same name but different content exists, the imported
          prompt is renamed
        - If a prompt does not exist, it is created
        """

        events = [rx.clear_selected_files("exercises_upload")]

        if self.current_lecture_id is None:
            return [rx.redirect(routes.MY_LECTURES)]

        if not files:
            return events

        try:
            file_content = await files[0].read()
            num_imported_exercises, new_prompts, prompt_renames = _import_exercises(
                self.current_lecture_id, file_content
            )

            # Refresh UI
            self.on_load()

            # Add success toast
            events.append(
                rx.toast.success(
                    BT.successfully_imported_exercises(
                        self.language, num_imported_exercises
                    ),
                    duration=10000,
                    position="bottom-center",
                    invert=True,
                )
            )

            # build window alert message for new/renamed prompts
            window_alert_msg = ""
            if new_prompts:
                new_prompts_list = ", ".join(new_prompts)
                window_alert_msg += (
                    BT.added_new_prompts(self.language, new_prompts_list) + "\n\n"
                )

            if prompt_renames:
                renamed_prompts_list = "\n".join(
                    [f"'{old}' -> '{new}'" for old, new in prompt_renames]
                )
                window_alert_msg += BT.added_and_renamed_conflicting_prompts(
                    self.language, renamed_prompts_list
                )

            if window_alert_msg:
                events.append(rx.window_alert(window_alert_msg))

        except Exception as e:
            # Catch and show any errors
            events.append(
                rx.toast.error(
                    str(e),
                    duration=5000,
                    position="bottom-center",
                    invert=True,
                )
            )

        return events

    @rx.event
    def remove_selected_tag(self, tag: str):
        """Remove a tag from the list of selected tags."""
        if tag in self.selected_tags:
            self.selected_tags.remove(tag)

    @rx.event
    @state_require_lecture_role(LectureRole.OWNER)
    def save_exercise(self, mode: DialogMode, form_data: dict):
        """Save new or edited exercise."""
        if self.current_lecture_id is None:
            return rx.redirect(routes.MY_LECTURES)

        update_existing = mode == DialogMode.EDIT

        with rx.session() as session:
            form_data["title"] = form_data["title"][
                : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["title"]
            ]
            form_data["description"] = form_data["description"][
                : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["description"]
            ]

            if not form_data["title"]:
                return rx.window_alert("Please enter a title for the exercise.")
            if not form_data["description"]:
                return rx.window_alert("Please enter a description for the exercise.")
            if not self.lesson_context:
                return rx.window_alert(
                    "Please add some lesson context to the exercise."
                )
            if self.current_prompt_id == "":
                return rx.window_alert(
                    "Please select a prompt template for the exercise."
                )

            if self._lecture_exercise_title_conflicts_with_db(
                title=form_data["title"],
                ignore_id=self.edited_exercise_id if update_existing else None,
            ):
                return rx.window_alert(
                    BT.exercise_title_already_exists(self.language, form_data["title"])
                )

            tags = list(
                session.exec(
                    select(Tag).where(
                        Tag.lecture_id == self.current_lecture_id,
                        Tag.name.in_(self.selected_tags),  # type: ignore
                    )
                ).all()
            )

            if update_existing:
                exercise = session.exec(
                    select(Exercise).where(
                        Exercise.id == self.edited_exercise_id,
                        Exercise.lecture_id == self.current_lecture_id,
                    )
                ).one_or_none()
                if exercise is None:
                    return rx.toast.error(
                        BT.exercise_does_not_exist_anymore(self.language),
                        duration=7000,
                        position="bottom-center",
                        invert=True,
                    )

                exercise.title = form_data["title"]
                exercise.description = form_data["description"]
                exercise.lesson_context = self.lesson_context
                exercise.prompt_id = self.get_current_prompt_id()
                exercise.is_hidden = self.current_hidden_state
                exercise.tags = tags
            else:
                exercise = Exercise(
                    title=form_data["title"],
                    description=form_data["description"],
                    lesson_context=self.lesson_context,
                    prompt_id=self.get_current_prompt_id(),
                    lecture_id=self.current_lecture_id,
                    is_hidden=self.current_hidden_state,
                    tags=tags,
                )

            # set deadline and days to complete
            alert, deadline, days_to_complete = (
                self._get_deadline_and_days_to_complete()
            )
            # alert the user if no values were provided
            if alert:
                return alert
            exercise.deadline = deadline
            exercise.days_to_complete = days_to_complete

            session.add(exercise)
            session.commit()

            self.load_exercises()
            self.close_dialog()

        if update_existing:
            success_msg = BT.changes_saved(self.language)
        else:
            success_msg = BT.exercise_added(self.language)

        return rx.toast.success(
            success_msg,
            duration=5000,
            position="bottom-center",
            invert=True,
        )

    @override
    @rx.event
    def load_filtered_data(self):
        """implements the abstract method from SearchMixin"""
        self.load_exercises()

    def load_exercises(self):
        """Get exercises from db."""
        if self.current_lecture_id is None:
            self.exercises = []
            self.beta_exercises = []
            self.editing_periods = {}
            self.exercise_is_started = {}
            self.exercise_is_selected = {}
            return

        with rx.session() as session:
            # load exercises
            query_exercises = (
                select(Exercise)
                .options(
                    selectinload(Exercise.tags),  # type: ignore
                    selectinload(Exercise.prompt),  # type: ignore
                )
                .where(Exercise.lecture_id == self.current_lecture_id)
            )

            query_exercises = query_exercises.where(self._search_condition())

            # get exercises from db and order by id descending
            self.exercises = list(
                session.exec(query_exercises.order_by(Exercise.id.desc())).all()  # type: ignore
            )

            query_beta_exercises = (
                select(BetaExercise)
                .options(selectinload(BetaExercise.tags))  # type: ignore
                .where(BetaExercise.lecture_id == self.current_lecture_id)
            )
            query_beta_exercises = query_beta_exercises.where(
                build_search_condition(self.search_terms, self._beta_search_fields())
            )
            self.beta_exercises = list(
                session.exec(
                    query_beta_exercises.order_by(BetaExercise.id.desc())  # type: ignore
                ).all()
            )

        # fill dictionarys with correct values for the currently loaded exercises
        self.editing_periods = {
            e.id: e.editing_period for e in self.exercises if e.id is not None
        }
        self.exercise_is_started = {
            e.id: e.is_started for e in self.exercises if e.id is not None
        }
        self.exercise_is_selected = {
            e.id: False for e in self.exercises if e.id is not None
        }

    @rx.event
    def load_tags(self):
        """Get tags from db."""
        if self.current_lecture_id is None:
            self.tag_list = []
            self.tag_names = []
            return

        with rx.session() as session:
            # load tags
            query_tags = (
                select(Tag)
                .where(Tag.lecture_id == self.current_lecture_id)
                .order_by(func.lower(Tag.name))
            )
            self.tag_list = list(session.exec(query_tags).all())
            self.tag_names = [tag.name for tag in self.tag_list]

    @rx.event
    def toggle_visibility(self, exercise: Exercise):
        """Toggle the visibility of an exercise."""
        with rx.session() as session:
            # load exercise object from db
            _exercise = session.exec(
                select(Exercise).where(
                    Exercise.id == exercise.id,
                    Exercise.lecture_id == self.current_lecture_id,
                )
            ).one_or_none()

            if _exercise is None:
                return rx.toast.error(
                    BT.exercise_does_not_exist_anymore(self.language),
                    duration=7000,
                    position="bottom-center",
                    invert=True,
                )

            # toggle visibility
            _exercise.is_hidden = not _exercise.is_hidden
            session.commit()
            # update the is_hidden field of the exercise in the state
            for i, e in enumerate(self.exercises):
                if e.id == exercise.id:
                    self.exercises[i].is_hidden = _exercise.is_hidden
                    break

    @rx.event
    @state_require_lecture_role(LectureRole.OWNER)
    def toggle_beta_visibility(self, exercise_id: int):
        """Toggle the visibility of a Beta AI exercise."""
        with rx.session() as session:
            exercise = session.get(BetaExercise, exercise_id)
            if exercise is None or exercise.lecture_id != self.current_lecture_id:
                return rx.toast.error(
                    BT.exercise_does_not_exist_anymore(self.language),
                    duration=7000,
                    position="bottom-center",
                    invert=True,
                )
            exercise.is_hidden = not exercise.is_hidden
            session.add(exercise)
            session.commit()
        self.load_exercises()

    @rx.event
    def reset_exercise_form(self):
        """Reset the exercise form."""
        self.edited_exercise_id = None
        self.edited_exercise_title = ""
        self.edited_exercise_description = ""
        self.lesson_context = ""
        self.lesson_file_name = ""
        self.selected_tags = []
        self.current_prompt_id = ""
        self.current_hidden_state = False
        self.current_deadline = ""
        self.current_days_to_complete = ""
        self.use_deadline = True

    def delete_exercise(self, id: int):
        """Delete an exercise from the db."""
        with rx.session() as session:
            exercise = session.exec(select(Exercise).where(Exercise.id == id)).first()
            if exercise is None or exercise.lecture_id != self.current_lecture_id:
                return rx.toast.error(
                    BT.exercise_does_not_exist_anymore(self.language),
                    duration=7000,
                    position="bottom-center",
                    invert=True,
                )

            session.delete(exercise)
            session.commit()
        self.load_exercises()

        return rx.toast.success(
            BT.exercise_deleted(self.language),
            duration=2500,
            position="bottom-center",
            invert=True,
        )

    @rx.event
    @state_require_lecture_role(LectureRole.OWNER)
    def delete_beta_exercise(self, exercise_id: int | None):
        """Delete a Beta AI exercise from the current lecture."""
        if exercise_id is None:
            return
        with rx.session() as session:
            exercise = session.get(BetaExercise, exercise_id)
            if exercise is None or exercise.lecture_id != self.current_lecture_id:
                return rx.toast.error(
                    BT.exercise_does_not_exist_anymore(self.language),
                    duration=7000,
                    position="bottom-center",
                    invert=True,
                )
            session.delete(exercise)
            session.commit()
        self.load_exercises()
        return rx.toast.success(
            BT.exercise_deleted(self.language),
            duration=2500,
            position="bottom-center",
            invert=True,
        )

    def _load_exercise(self, exercise: Exercise):
        """load the exercise into the state variables."""
        # load the exercise from the state variable so it also contains the tags.
        # Because the argument exercise for some reason does not have the tags loaded.
        for i, e in enumerate(self.exercises):
            if e.id == exercise.id:
                exercise = self.exercises[i]
                break

        self.edited_exercise_id = exercise.id
        self.edited_exercise_title = exercise.title
        self.edited_exercise_description = exercise.description
        self.current_prompt_id = str(exercise.prompt_id or "")
        self.lesson_context = exercise.lesson_context
        self.selected_tags = [tag.name for tag in exercise.tags]
        self.lesson_file_name = ""  # reset lesson_file_name
        self.current_hidden_state = exercise.is_hidden
        self.current_deadline = (
            to_tz_aware(exercise.deadline)
            .astimezone(ZoneInfo(gv.TIME_ZONE))
            .strftime("%Y-%m-%dT%H:%M")
            if exercise.deadline
            else ""
        )
        self.current_days_to_complete = (
            str(exercise.days_to_complete) if exercise.days_to_complete else ""
        )
        self.use_deadline = (
            exercise.deadline is not None and exercise.days_to_complete is not None
        )

    @rx.event
    def open_add_dialog(self):
        """Open the add/edit dialog."""
        self.reset_exercise_form()
        default_prompt = next(
            (
                prompt
                for prompt in self.prompts
                if prompt.id == self.current_default_prompt_id
            ),
            None,
        )
        selected_prompt = default_prompt or (self.prompts[0] if self.prompts else None)
        self.current_prompt_id = str(selected_prompt.id) if selected_prompt else ""
        self.add_exercise_dialog_is_open = True

    @rx.event
    def open_edit_dialog(self, exercise: Exercise):
        """Open the edit dialog for an exercise."""
        self._load_exercise(exercise)
        self.edit_exercise_dialog_is_open = True

    @rx.event
    def close_dialog(self):
        """Close the add/edit dialog."""
        self.add_exercise_dialog_is_open = False
        self.edit_exercise_dialog_is_open = False
        self.reset_exercise_form()

    def _get_deadline_and_days_to_complete(
        self,
    ) -> tuple[rx.event.EventSpec | None, datetime | None, int | None]:
        """
        set deadline and days to complete if use_deadline is True
        returns a tuple of (alert, deadline, days_to_complete)
        """
        deadline = None
        days_to_complete = None

        if self.use_deadline:
            if not self.current_deadline or not self.current_days_to_complete:
                return (
                    rx.window_alert(
                        "Please enter both a deadline and days to complete."
                    ),
                    None,
                    None,
                )

            deadline = datetime.fromisoformat(self.current_deadline)
            # The datetime set via the UI does not have a timezone specified, so we
            # explicitly need to set it here.
            deadline = deadline.replace(tzinfo=ZoneInfo(gv.TIME_ZONE))
            days_to_complete = int(self.current_days_to_complete)

        return None, deadline, days_to_complete


class LectureManageTagsState(LectureManageExercisesState):
    """State for the tags management."""

    add_tag_dialog_is_open: bool = False
    edit_tag_dialog_is_open: bool = False
    new_tag_name: str = ""
    new_renamed_tag_name: str = ""
    editing_tag_id: int | None = None

    @rx.event
    def set_add_tag_dialog_is_open(self, is_open: bool):
        """Set the add tag dialog is open flag."""
        self.add_tag_dialog_is_open = is_open

    @rx.event
    def set_edit_tag_dialog_is_open(self, is_open: bool):
        """Set the edit tag dialog is open flag."""
        self.edit_tag_dialog_is_open = is_open
        if not is_open:
            self.new_renamed_tag_name = ""

    @rx.event
    def set_new_tag_name(self, tag_name: str):
        """Set the new tag name."""
        self.new_tag_name = tag_name[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["tag_name"]
        ]

    @rx.event
    def set_new_renamed_tag_name(self, tag_name: str):
        """Set the renamed tag name."""
        self.new_renamed_tag_name = tag_name[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["tag_name"]
        ]

    @rx.var(initial_value={})
    def exercises_per_tag(self) -> dict[int, int]:
        """
        Return a dictionary with the number of exercises for each tag.
        Format: {tag_id: number_of_exercises_with_tag}
        """
        self.exercises  # update when exercises change # noqa: B018
        self.beta_exercises  # update when Beta AI exercises change # noqa: B018
        with rx.session() as session:
            stmt = (
                select(ExerciseTagLink.tag_id, func.count())
                .where(
                    ExerciseTagLink.exercise_id == Exercise.id,
                    Exercise.lecture_id == self.current_lecture_id,
                )
                .group_by(ExerciseTagLink.tag_id)  # type: ignore
            )

            # append 0 for tags without exercises
            counts = {tag.id: 0 for tag in self.tag_list}
            for tag_id, c in list(session.exec(stmt).all()):
                counts[tag_id] = c

            beta_stmt = (
                select(BetaExerciseTagLink.tag_id, func.count())
                .where(
                    BetaExerciseTagLink.beta_exercise_id == BetaExercise.id,
                    BetaExercise.lecture_id == self.current_lecture_id,
                )
                .group_by(BetaExerciseTagLink.tag_id)  # type: ignore
            )
            for tag_id, c in list(session.exec(beta_stmt).all()):
                counts[tag_id] = counts.get(tag_id, 0) + c

            return counts  # type: ignore

    @rx.event
    def open_edit_tag_dialog(self, tag_id, current_name):
        """Sets the tag to edit and opens the dialog"""
        self.editing_tag_id = tag_id
        self.new_renamed_tag_name = current_name
        self.set_edit_tag_dialog_is_open(True)

    @rx.event
    def add_new_tag(self):
        """Add tags to db."""
        if self.current_lecture_id is None:
            return rx.redirect(routes.MY_LECTURES)

        self.new_tag_name = self.new_tag_name[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["tag_name"]
        ]

        if not self.new_tag_name:
            return rx.window_alert("Please enter a tag name.")

        with rx.session() as session:
            existing_tag = session.exec(
                select(Tag).where(
                    Tag.name == self.new_tag_name,
                    Tag.lecture_id == self.current_lecture_id,
                )
            ).one_or_none()

            if existing_tag is not None:
                return rx.window_alert("Tag exists already.")

            new_tag = Tag(
                name=self.new_tag_name,
                lecture_id=self.current_lecture_id,
            )
            session.add(new_tag)
            session.commit()
            self.load_tags()

            if self.add_exercise_dialog_is_open or self.edit_exercise_dialog_is_open:
                self.selected_tags.append(self.new_tag_name)

            self.add_tag_dialog_is_open = False

            # Reset input field after success
            self.new_tag_name = ""

            return rx.toast.success(
                BT.tag_was_added(self.language),
                duration=2500,
                position="bottom-center",
                invert=True,
            )

    @rx.event
    def edit_tag_name(self):
        """Edit a tag's name in the db."""
        if self.current_lecture_id is None:
            return rx.redirect(routes.MY_LECTURES)

        self.new_renamed_tag_name = self.new_renamed_tag_name[
            : LECTURE_MANAGE_EXERCISES_FIELD_MAX_LENGTHS["tag_name"]
        ]

        with rx.session() as session:
            tag_to_edit = session.get(Tag, self.editing_tag_id)

            if tag_to_edit is None or tag_to_edit.lecture_id != self.current_lecture_id:
                return rx.window_alert("Tag not found.")

            # check if new name already exists
            existing_tag = session.exec(
                select(Tag).where(
                    Tag.name == self.new_renamed_tag_name,
                    Tag.lecture_id == self.current_lecture_id,
                    Tag.id != self.editing_tag_id,
                )
            ).one_or_none()

            if existing_tag is not None:
                return rx.toast.error(
                    BT.tagname_already_exists(self.language),
                    duration=2500,
                    position="bottom-center",
                    invert=True,
                )

            tag_to_edit.name = self.new_renamed_tag_name
            session.add(tag_to_edit)
            session.commit()

            # load tags and exercises again to update the tag names
            self.load_tags()
            self.load_exercises()

            # close dialog
            self.set_edit_tag_dialog_is_open(False)

            return rx.toast.success(
                BT.tag_renamed_successfully(self.language),
                duration=2500,
                position="bottom-center",
                invert=True,
            )

    @rx.event
    def delete_tag(self, tag_id):
        """Delete a tag from the db."""
        if self.current_lecture_id is None:
            return rx.redirect(routes.MY_LECTURES)

        with rx.session() as session:
            tag_to_delete = session.get(Tag, tag_id)

            if (
                tag_to_delete is None
                or tag_to_delete.lecture_id != self.current_lecture_id
            ):
                return rx.window_alert("Tag not found.")

            session.delete(tag_to_delete)
            session.commit()
            self.load_tags()
            self.load_exercises()

            return rx.toast.success(
                BT.tag_deleted(self.language),
                duration=2500,
                position="bottom-center",
                invert=True,
            )
