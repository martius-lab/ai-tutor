"""Components for the Beta AI chat skeleton page."""

import reflex as rx

import aitutor.global_vars as gv
from aitutor.language_state import LanguageState as LS
from aitutor.pages.beta_ai_chat.state import BetaAIChatState


def chat_message(message: dict[str, str]) -> rx.Component:
    """Render one Beta AI chat message using the normal exercise chat bubble style."""
    return rx.box(
        rx.markdown(
            message["content"].replace("\n", "  \n"),
            background_color=rx.cond(
                message["role"] == "student",
                rx.color("accent", 3),
                rx.color("gray", 3),
            ),
            color=rx.cond(
                message["role"] == "student",
                rx.color("accent", 12),
                rx.color("gray", 12),
            ),
            text_align="left",
            display="inline-block",
            padding="1em",
            border_radius="8px",
            max_width=["30em", "30em", "50em", "50em", "50em", "50em"],
        ),
        text_align=rx.cond(
            message["role"] == "student",
            "right",
            "left",
        ),
        margin_top="1em",
        width="100%",
    )


def messages_panel() -> rx.Component:
    """Render the current Beta AI chat messages in the normal chat scroll style."""
    return rx.auto_scroll(
        rx.cond(
            BetaAIChatState.messages.length() == 0,  # type: ignore
            rx.callout(LS.beta_ai_no_messages, icon="info", width="100%"),
            rx.foreach(BetaAIChatState.messages, chat_message),
        ),
        scroll_to_bottom_on_update=True,
        width="100%",
        flex="1",
        padding_right="8px",
    )


def analysis_preference() -> rx.Component:
    """Keep the per-exercise analysis option reachable below the chat controls."""
    return rx.flex(
        rx.text(
            rx.flex(
                rx.switch(
                    checked=BetaAIChatState.analysis_allowed,
                    on_change=BetaAIChatState.set_analysis_allowed,
                    size="1",
                ),
                LS.beta_ai_analysis_label,
                align="center",
                spacing="2",
            ),
            as_="label",
            size="2",
        ),
        rx.dialog.root(
            rx.dialog.trigger(
                rx.button(
                    LS.beta_ai_analysis_details,
                    variant="ghost",
                    size="1",
                    type="button",
                )
            ),
            rx.dialog.content(
                rx.dialog.title(LS.beta_ai_analysis_details),
                rx.markdown(LS.beta_ai_privacy_addendum),
                rx.text(LS.beta_ai_analysis_explanation, size="2"),
                rx.box(
                    rx.dialog.close(rx.button("OK", variant="soft", type="button")),
                    margin_top="1em",
                ),
                max_width="32em",
            ),
        ),
        align="center",
        justify="between",
        wrap="wrap",
        gap="2",
        width="100%",
    )


def report_conversation_button() -> rx.Component:
    """Render the standard report dialog for the Beta AI conversation."""
    return rx.alert_dialog.root(
        rx.hover_card.root(
            rx.hover_card.trigger(
                rx.alert_dialog.trigger(
                    rx.button(
                        rx.icon("flag", size=20),
                        _hover={"cursor": "pointer"},
                    ),
                ),
            ),
            rx.hover_card.content(rx.text(LS.report_problematic_chat)),
        ),
        rx.alert_dialog.content(
            rx.alert_dialog.title(LS.report_conversation),
            rx.alert_dialog.description(
                rx.vstack(
                    rx.text_area(
                        placeholder=LS.report_placeholder,
                        value=BetaAIChatState.report_text,
                        on_change=BetaAIChatState.set_report_text,
                        width="100%",
                        rows="4",
                        max_length=gv.REPORT_MAX_LEN,
                    ),
                    rx.text(
                        f"{BetaAIChatState.report_char_count} / {gv.REPORT_MAX_LEN}",
                        size="2",
                        text_align="right",
                        width="100%",
                        color=rx.cond(
                            BetaAIChatState.report_char_count > gv.REPORT_MAX_LEN,
                            rx.color("red", 11),
                            rx.color("gray", 11),
                        ),
                    ),
                    spacing="2",
                )
            ),
            rx.hstack(
                rx.alert_dialog.cancel(
                    rx.button(
                        LS.cancel,
                        variant="outline",
                        _hover={"cursor": "pointer"},
                    ),
                ),
                rx.alert_dialog.action(
                    rx.button(
                        LS.submit,
                        on_click=BetaAIChatState.submit_report,
                        disabled=~BetaAIChatState.report_is_valid,
                        _hover=rx.cond(
                            BetaAIChatState.report_is_valid,
                            {"cursor": "pointer"},
                            {"cursor": "not-allowed"},
                        ),
                    ),
                ),
                justify="end",
                spacing="3",
            ),
        ),
    )


def message_input() -> rx.Component:
    """Render the Beta AI student message input in the normal chat form style."""

    def text_area_with_key_submit(with_key_submit: bool) -> rx.Component:
        return rx.text_area(
            name="student_message",
            placeholder=LS.your_answer,
            value=BetaAIChatState.student_message,
            on_change=BetaAIChatState.set_student_message,
            max_length=gv.CHAT_MESSAGE_MAX_LEN,
            required=True,
            width="100%",
            max_height="40vh",
            enter_key_submit=with_key_submit,
            resize="vertical",
            rows="4",
        )

    return rx.form(
        rx.vstack(
            rx.cond(
                BetaAIChatState.token_limit_reached,
                rx.callout(
                    LS.token_limit_message,
                    icon="triangle-alert",
                    color_scheme="red",
                    width="100%",
                    variant="surface",
                ),
                rx.fragment(
                    rx.desktop_only(
                        text_area_with_key_submit(True),
                        width="100%",
                    ),
                    rx.mobile_and_tablet(
                        text_area_with_key_submit(False),
                        width="100%",
                    ),
                ),
            ),
            rx.hstack(
                beta_submit_button(),
                rx.spacer(),
                rx.button(
                    rx.icon("send-horizontal", size=20),
                    type="submit",
                    loading=BetaAIChatState.running_diagnosis,
                    disabled=~BetaAIChatState.can_send_message,
                    _hover=rx.cond(
                        BetaAIChatState.can_send_message,
                        {"cursor": "pointer"},
                        {"cursor": "not-allowed"},
                    ),
                ),
                width="100%",
            ),
            spacing="3",
            width="100%",
        ),
        on_submit=BetaAIChatState.send_message,
        reset_on_submit=True,
    )


def beta_submit_button() -> rx.Component:
    """Render the Beta AI submit button in the chat action row."""
    return rx.cond(
        BetaAIChatState.is_overdue,
        rx.hover_card.root(
            rx.hover_card.trigger(
                rx.button(
                    LS.submit,
                    color_scheme="green",
                    type="button",
                    disabled=True,
                    _hover={"cursor": "disabled"},
                ),
            ),
            rx.hover_card.content(rx.text(LS.deadline_has_passed_info)),
        ),
        rx.button(
            LS.submit,
            color_scheme="green",
            type="button",
            on_click=BetaAIChatState.submit_beta_conversation,
            disabled=~BetaAIChatState.can_submit_conversation,
            _hover=rx.cond(
                BetaAIChatState.can_submit_conversation,
                {"cursor": "pointer"},
                {"cursor": "not-allowed"},
            ),
        ),
    )


def beta_submission_status() -> rx.Component:
    """Render compact Beta AI submission status for the page header."""
    return rx.cond(
        BetaAIChatState.conversation_is_submitted,
        rx.hstack(
            rx.hover_card.root(
                rx.hover_card.trigger(
                    rx.button(
                        rx.icon("eye", size=20),
                        on_click=rx.redirect(BetaAIChatState.beta_finished_view_url),
                        _hover={"cursor": "pointer"},
                    ),
                ),
                rx.hover_card.content(rx.text(LS.beta_ai_view_submission)),
            ),
            rx.desktop_only(
                rx.text(
                    LS.beta_ai_last_submit,
                    rx.cond(
                        BetaAIChatState.submit_time_stamp,
                        rx.moment(
                            date=BetaAIChatState.submit_time_stamp,
                            format=gv.MOMENT_DEADLINE_FORMAT,
                            tz=gv.TIME_ZONE,
                        ),
                    ),
                    color_scheme="green",
                ),
            ),
            rx.icon("circle-check", color=gv.GREEN_CHECK_COLOR, size=30),
            align="center",
        ),
        rx.cond(
            ~BetaAIChatState.is_overdue,
            rx.hstack(
                rx.icon("info", size=20),
                rx.text(LS.not_submitted_yet),
                spacing="1",
                align="center",
            ),
        ),
    )
