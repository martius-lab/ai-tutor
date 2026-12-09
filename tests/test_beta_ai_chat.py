"""Regression tests for Level AI chat persistence and submission."""

import asyncio
import inspect
from contextlib import contextmanager
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from zoneinfo import ZoneInfo

import pytest

import aitutor.global_vars as gv
from aitutor.auth.state import SessionState
from aitutor.beta_ai.diagnosis import DiagnosisResponse
from aitutor.beta_ai.policy import PolicyPreview
from aitutor.beta_ai.schemas import OpenAIUsageError
from aitutor.beta_ai.tutor_turn import TutorTurnResponse
from aitutor.global_vars import TIME_ZONE
from aitutor.models import BetaExercise
from aitutor.pages.beta_ai_chat import state as chat
from aitutor.pages.beta_ai_chat.components import beta_submit_button


@pytest.mark.parametrize("overdue", [True, False])
def test_submission_rechecks_deadline(monkeypatch, overdue):
    exercise = BetaExercise(
        title="Test",
        lecture_id=1,
        deadline=datetime.now(ZoneInfo(TIME_ZONE))
        + timedelta(days=-1 if overdue else 1),
    )
    result = SimpleNamespace(completed_at=None)
    session = Mock()
    session.get.return_value = exercise
    session.exec.return_value.one_or_none.return_value = result

    @contextmanager
    def session_context():
        yield session

    monkeypatch.setattr(chat.rx, "session", session_context)
    state = SimpleNamespace(
        running_diagnosis=False,
        _has_current_chat_access=lambda: True,
        _completion_unlocked=True,
        _current_beta_exercise_id=1,
        _current_userinfo_id=2,
        messages=[{"role": "student", "content": "Answer"}],
        language="en",
        conversation_is_submitted=False,
    )
    submit = inspect.unwrap(chat.BetaAIChatState.submit_beta_conversation.fn)
    submit(state)
    assert state.is_overdue is overdue
    assert state.conversation_is_submitted is not overdue
    assert session.commit.call_count == (0 if overdue else 1)


def test_student_message_is_limited_like_the_classic_chat():
    state = SimpleNamespace(student_message="")
    set_message = inspect.unwrap(chat.BetaAIChatState.set_student_message.fn)
    set_message(state, "x" * (gv.CHAT_MESSAGE_MAX_LEN + 10))
    assert len(state.student_message) == gv.CHAT_MESSAGE_MAX_LEN


def test_submission_does_not_run_during_diagnosis():
    state = SimpleNamespace(running_diagnosis=True)
    submit = inspect.unwrap(chat.BetaAIChatState.submit_beta_conversation.fn)
    assert submit(state) is None


def test_trace_keeps_answered_concept_after_transition(monkeypatch):
    session = Mock()
    session.exec.return_value.all.return_value = []

    @contextmanager
    def session_context():
        yield session

    monkeypatch.setattr(chat.rx, "session", session_context)
    state = SimpleNamespace(
        _current_beta_exercise_id=1,
        _current_userinfo_id=2,
        _selected_concept_id=20,
    )
    chat.BetaAIChatState._append_trace_to_db(
        state,  # type: ignore[arg-type]
        beta_exercise_result_id=3,
        beta_concept_id=10,
        trace_entry={"concept_label": "Answered concept"},
    )
    trace = session.add.call_args.args[0]
    assert trace.beta_concept_id == 10
    assert trace.concept_label == "Answered concept"
    assert trace.turn_index == 1


def test_save_forwards_answered_concept_id():
    state = Mock(
        spec=chat.BetaAIChatState,
        _save_conversation_to_db=Mock(return_value=3),
        _append_trace_to_db=Mock(return_value=(4, 5)),
    )
    trace = {"concept_label": "Answered concept"}
    chat.BetaAIChatState._save_conversation_and_trace(state, trace, beta_concept_id=10)
    state._append_trace_to_db.assert_called_once_with(
        beta_exercise_result_id=3, beta_concept_id=10, trace_entry=trace
    )
    assert state._last_trace_log_id == 4
    assert state._trace_history_count == 5


def test_append_tutor_turn_updates_question_context():
    state = SimpleNamespace(messages=[], language="en")
    turn = TutorTurnResponse(
        feedback_brief="Good start.",
        next_question="Why?",
        question_level="explain_reasoning",
        focus_core_point_id=14,
    )
    chat.BetaAIChatState._append_tutor_turn_message(state, turn)  # type: ignore[arg-type]
    assert state.messages[0]["role"] == "tutor"
    assert "Good start." in state.messages[0]["content"]
    assert state._current_question == "Why?"
    assert state._current_question_level == "explain_reasoning"
    assert state._current_focus_core_point_id == 14


def test_submit_button_constructs_with_reflex_condition():
    assert beta_submit_button() is not None


class ChatContext(SimpleNamespace):
    """Stand-in for the state proxy of the background send_message task.

    It uses the real turn helpers, so the tests run the actual turn logic and only
    replace database access and language model calls.
    """

    _start_turn = chat.BetaAIChatState._start_turn
    _diagnose_turn = chat.BetaAIChatState._diagnose_turn
    _fail_turn = chat.BetaAIChatState._fail_turn
    _finish_secure_concept = chat.BetaAIChatState._finish_secure_concept
    _introduce_next_concept = chat.BetaAIChatState._introduce_next_concept
    _plan_next_question = chat.BetaAIChatState._plan_next_question
    _generate_tutor_turn = chat.BetaAIChatState._generate_tutor_turn
    _replace_leaky_tutor_turn = chat.BetaAIChatState._replace_leaky_tutor_turn
    _record_finished_turn = chat.BetaAIChatState._record_finished_turn
    _finish_with_processing_error = chat.BetaAIChatState._finish_with_processing_error

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


def run_send_message(state) -> list:
    """Run send_message to the end and return the events it yields."""

    async def run_turn():
        return [event async for event in chat.BetaAIChatState.send_message.fn(state)]

    return asyncio.run(run_turn())


def test_completion_trace_retains_finished_concept_context(monkeypatch):
    diagnosis = DiagnosisResponse(diagnosis_pattern="sufficient_for_completion")
    monkeypatch.setattr(
        chat, "run_structured_llm_diagnosis", AsyncMock(return_value=diagnosis)
    )
    monkeypatch.setattr(
        chat,
        "validate_and_normalize_diagnosis",
        Mock(
            return_value=SimpleNamespace(
                diagnosis=diagnosis,
                llm_suggested_pattern=diagnosis.diagnosis_pattern,
                errors=[],
                warnings=[],
            )
        ),
    )
    monkeypatch.setattr(chat, "preview_policy_action", Mock())
    monkeypatch.setattr(
        chat,
        "build_diagnosis_trace",
        Mock(return_value=SimpleNamespace(model_dump=dict)),
    )
    state = ChatContext(
        _has_current_chat_access=lambda: True,
        student_message="My answer",
        token_limit_reached=False,
        _selected_concept_id=10,
        running_diagnosis=False,
        messages=[],
        exercise_title="Exercise",
        _selected_concept_label="Finished concept",
        _selected_concept_description="Description",
        _core_points=[],
        _misconceptions=[],
        _current_question="Explain",
        _current_question_level="apply_or_compare",
        _current_focus_core_point_id=None,
        _level_status={"apply_or_compare": "passed"},
        _cumulative_covered_core_point_ids=[],
        _cumulative_missing_core_point_ids=[],
        _save_conversation_to_db=Mock(),
        _build_cumulative_diagnosis=Mock(return_value=diagnosis),
        _concept_state="secure",
        _active_misconceptions=[{"label": "Old active"}],
        _resolved_misconceptions=[{"label": "Old resolved"}],
        _save_last_policy_action_to_student_state=Mock(),
        _generate_concept_intro_turn=AsyncMock(return_value=TutorTurnResponse()),
        _append_tutor_turn_message=Mock(),
        _save_conversation_and_trace=Mock(),
    )

    def advance():
        state._selected_concept_id = 20
        state._level_status = {}
        state._active_misconceptions = []
        state._resolved_misconceptions = []
        return {"advanced": True, "previous_label": "Finished concept"}

    state._advance_to_next_incomplete_concept = advance

    run_send_message(state)
    trace = state._save_conversation_and_trace.call_args.args[0]
    assert state._save_conversation_and_trace.call_args.kwargs == {
        "beta_concept_id": 10
    }
    assert trace["active_misconceptions"] == [{"label": "Old active"}]
    assert trace["resolved_misconceptions"] == [{"label": "Old resolved"}]
    assert trace["level_status"] == {"apply_or_compare": "passed"}
    assert trace["next_concept_level_status"] == {}
    assert state.running_diagnosis is False


def with_tokens(response, tokens):
    response.tokens_used = tokens
    return response


POLICY = PolicyPreview(
    rule_id="R-TEST",
    action="ask_targeted_followup",
    rationale="Test",
    suggested_prompt="Ask a follow-up question.",
)


def normal_turn_state(monkeypatch, **replacements):
    """Return a chat state for a turn on an unfinished concept, with stubbed I/O."""
    diagnosis = with_tokens(DiagnosisResponse(diagnosis_pattern="unclear"), 3)
    functions = {
        "run_structured_llm_diagnosis": AsyncMock(return_value=diagnosis),
        "validate_and_normalize_diagnosis": Mock(
            return_value=SimpleNamespace(
                diagnosis=diagnosis,
                llm_suggested_pattern=diagnosis.diagnosis_pattern,
                errors=[],
                warnings=[],
            )
        ),
        "preview_policy_action": Mock(return_value=POLICY),
        "choose_question_level": Mock(return_value="explain_reasoning"),
        "should_use_level_transition_policy": Mock(return_value=False),
        "policy_preview_for_level_repair": Mock(return_value=None),
        "run_tutor_turn_generation": AsyncMock(
            return_value=with_tokens(TutorTurnResponse(next_question="Why?"), 7)
        ),
        "tutor_turn_reveals_answer": Mock(return_value=False),
        "build_diagnosis_trace": Mock(return_value=SimpleNamespace(model_dump=dict)),
    }
    functions.update(replacements)
    for name, function in functions.items():
        monkeypatch.setattr(chat, name, function)
    return ChatContext(
        language="en",
        _has_current_chat_access=lambda: True,
        student_message="My answer",
        token_limit_reached=False,
        _selected_concept_id=10,
        running_diagnosis=False,
        messages=[],
        exercise_title="Exercise",
        _selected_concept_label="Concept",
        _selected_concept_description="Description",
        _core_points=[],
        _misconceptions=[],
        _current_question="Explain",
        _current_question_level="basic_understanding",
        _current_focus_core_point_id=None,
        _level_status={"basic_understanding": "passed"},
        _cumulative_covered_core_point_ids=[],
        _cumulative_missing_core_point_ids=[],
        _concept_state="developing",
        _active_misconceptions=[],
        _resolved_misconceptions=[],
        _save_conversation_to_db=Mock(),
        _build_cumulative_diagnosis=Mock(return_value=diagnosis),
        _save_last_policy_action_to_student_state=Mock(),
        _append_tutor_turn_message=Mock(),
        _save_conversation_and_trace=Mock(),
    )


def saved_token_counts(state) -> list[int]:
    return [
        call.kwargs["tokens_to_add"]
        for call in state._save_conversation_to_db.call_args_list
    ]


def test_turn_saves_tokens_reply_and_trace(monkeypatch):
    state = normal_turn_state(monkeypatch)

    run_send_message(state)

    assert saved_token_counts(state) == [3, 7]
    reply = state._append_tutor_turn_message.call_args.args[0]
    assert reply.next_question == "Why?"
    trace = state._save_conversation_and_trace.call_args.args[0]
    assert trace["generated_tutor_turn"] == reply.model_dump()
    assert trace["current_question"] == "Explain"
    assert state._save_conversation_and_trace.call_args.kwargs == {
        "beta_concept_id": 10
    }
    assert state.last_policy_action == POLICY.action
    assert state.messages == [{"role": "student", "content": "My answer"}]
    assert state.student_message == ""
    assert state.running_diagnosis is False


def test_failed_diagnosis_saves_used_tokens_and_shows_error(monkeypatch):
    state = normal_turn_state(
        monkeypatch,
        run_structured_llm_diagnosis=AsyncMock(
            side_effect=OpenAIUsageError("No result", tokens_used=5)
        ),
    )

    events = run_send_message(state)

    assert saved_token_counts(state) == [5]
    assert state.messages[-1]["role"] == "tutor"
    assert state.running_diagnosis is False
    assert events[-1] is not None
    assert state._save_conversation_and_trace.call_count == 0


def test_reply_that_still_reveals_the_answer_is_replaced(monkeypatch):
    fallback = TutorTurnResponse(next_question="Safe question")
    state = normal_turn_state(
        monkeypatch,
        tutor_turn_reveals_answer=Mock(return_value=True),
        repair_leaky_tutor_turn=AsyncMock(
            return_value=with_tokens(TutorTurnResponse(next_question="Leaky"), 8)
        ),
        safe_fallback_tutor_turn=Mock(return_value=fallback),
    )

    run_send_message(state)

    assert saved_token_counts(state) == [3, 7, 8]
    assert state._append_tutor_turn_message.call_args.args[0] is fallback


def test_only_intended_chat_methods_are_callable_from_the_browser():
    # Reflex exposes every public state method as an event that the browser can
    # trigger. Internal helpers (persisting results, traces or token counts) must stay
    # private, otherwise a student could call them directly.
    own_events = set(chat.BetaAIChatState.event_handlers) - set(
        SessionState.event_handlers
    )

    assert own_events == {
        "go_to_next_concept",
        "go_to_previous_concept",
        "on_load",
        "send_message",
        "set_analysis_allowed",
        "set_report_text",
        "set_student_message",
        "submit_beta_conversation",
        "submit_report",
    }


def test_missing_concept_state_is_logged(monkeypatch, caplog):
    session = Mock()
    session.exec.return_value.one_or_none.return_value = None

    @contextmanager
    def session_context():
        yield session

    monkeypatch.setattr(chat.rx, "session", session_context)
    state = SimpleNamespace(
        _current_userinfo_id=1, _current_beta_exercise_id=2, _selected_concept_id=3
    )

    chat.BetaAIChatState._save_last_policy_action_to_student_state(
        state,  # type: ignore[arg-type]
        "probe",
    )

    assert "No Level AI concept state" in caplog.text
    assert session.commit.call_count == 0


def test_only_displayed_chat_vars_are_sent_to_the_browser():
    # Public state vars are sent to the browser. Everything the page does not show,
    # in particular the core points and misconceptions of the exercise, must stay a
    # private backend var.
    own_vars = set(chat.BetaAIChatState.base_vars) - set(SessionState.base_vars)

    assert own_vars == {
        "analysis_allowed",
        "conversation_is_submitted",
        "exercise_description",
        "exercise_title",
        "is_overdue",
        "last_diagnosis_pattern",
        "last_policy_action",
        "last_policy_rule_id",
        "last_trace_json",
        "messages",
        "report_text",
        "running_diagnosis",
        "source_material_filename",
        "student_message",
        "submit_time_stamp",
    }
