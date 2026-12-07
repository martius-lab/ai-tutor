"""Components for the login and for the registration page."""

import reflex as rx
import reflex_local_auth
from reflex_local_auth.pages.components import MIN_WIDTH

from aitutor import components, routes
from aitutor.language_state import LanguageState
from aitutor.pages.legal_infos.loader_functions import get_privacy_notice_short
from aitutor.pages.login_and_registration.state import (
    AUTH_FIELD_MAX_LENGTHS,
    MyLoginState,
    MyRegisterState,
)


def input(name, placeholder, **props) -> rx.Component:
    """Render a 100% width input with a placeholder."""
    return rx.input(
        placeholder=placeholder,
        id=name,
        name=name,
        width="100%",
        **props,
    )


def password_input(name, **props) -> rx.Component:
    """Wrapper around components.password_input with width set to 100%."""
    return components.password_input(id=name, name=name, width="100%", **props)


# login --------------------------------------------------------------------------------


def login_error() -> rx.Component:
    """Render the login error message."""
    return rx.cond(
        reflex_local_auth.LoginState.error_message != "",
        rx.callout(
            reflex_local_auth.LoginState.error_message,
            icon="triangle_alert",
            color_scheme="red",
            role="alert",
            width="100%",
        ),
    )


def email_not_verified_notice() -> rx.Component:
    """Explain the missing email confirmation and offer to send a new mail."""
    return rx.cond(
        MyLoginState.email_not_verified,
        rx.callout(
            rx.vstack(
                rx.text(LanguageState.login_email_not_verified),
                rx.button(
                    LanguageState.resend_verification_email,
                    # without this, the button would submit the login form
                    type="button",
                    on_click=MyLoginState.resend_verification_email,
                    disabled=MyLoginState.resend_in_progress,
                    loading=MyLoginState.resend_in_progress,
                    _hover={"cursor": "pointer"},
                ),
                align_items="start",
                spacing="3",
            ),
            icon="mail",
            color_scheme="amber",
            role="alert",
            width="100%",
        ),
    )


def login_form() -> rx.Component:
    """Render the login form."""
    return rx.form(
        rx.vstack(
            rx.heading(LanguageState.login_heading, size="7"),
            login_error(),
            email_not_verified_notice(),
            rx.input(
                type="hidden",
                name="language",
                value=LanguageState.language,
                style={"display": "none"},
            ),
            rx.text(LanguageState.username),
            input(
                "username",
                placeholder=LanguageState.username,
                required=True,
                auto_focus=True,
                custom_attrs={"auto_complete": "username"},
            ),
            rx.text(LanguageState.password),
            password_input(
                "password",
                placeholder=LanguageState.password,
                required=True,
                custom_attrs={"auto_complete": "current-password"},
            ),
            rx.button(LanguageState.log_in, width="100%", _hover={"cursor": "pointer"}),
            rx.center(
                rx.link(LanguageState.register, href=routes.REGISTER),
                width="100%",
            ),
            min_width=MIN_WIDTH,
        ),
        on_submit=MyLoginState.on_submit,
    )


# register -----------------------------------------------------------------------------


def register_error() -> rx.Component:
    """Render the registration error message."""
    return rx.cond(
        MyRegisterState.error_message != "",
        rx.callout(
            MyRegisterState.error_message,
            icon="triangle_alert",
            color_scheme="red",
            role="alert",
            width="100%",
        ),
    )


def lecturer_token_info() -> rx.Component:
    """Show a note if a 'lecturer registration token' is used."""
    return rx.cond(
        MyRegisterState.lecturer_registration_token != "",
        rx.callout(
            LanguageState.registration_with_lecturer_token_info,
            icon="info",
            color_scheme="blue",
            role="alert",
            width="100%",
        ),
    )


def register_form() -> rx.Component:
    """Render the registration form."""
    privacy_notice = get_privacy_notice_short()
    return rx.form(
        rx.vstack(
            rx.heading(LanguageState.register_heading, size="7"),
            lecturer_token_info(),
            register_error(),
            rx.input(
                type="hidden",
                name="language",
                value=LanguageState.language,
                style={"display": "none"},
            ),
            rx.cond(
                MyRegisterState.lecturer_registration_token != "",
                rx.input(
                    type="hidden",
                    name="lecturer_registration_token",
                    value=MyRegisterState.lecturer_registration_token,
                    style={"display": "none"},
                ),
            ),
            rx.text(LanguageState.username),
            input(
                "username",
                placeholder=LanguageState.username,
                required=True,
                custom_attrs={"auto_complete": "username"},
                value=MyRegisterState.username,
                on_change=MyRegisterState.set_username,
                disabled=MyRegisterState.registration_in_progress,
                max_length=AUTH_FIELD_MAX_LENGTHS["username"],
            ),
            rx.text(LanguageState.email),
            input(
                "email",
                placeholder=LanguageState.email,
                type="email",
                required=True,
                custom_attrs={"auto_complete": "email"},
                value=MyRegisterState.email,
                on_change=MyRegisterState.set_email,
                disabled=MyRegisterState.registration_in_progress,
                max_length=AUTH_FIELD_MAX_LENGTHS["email"],
            ),
            rx.cond(
                MyRegisterState.allowed_email_domains,
                rx.text(
                    LanguageState.allowed_email_domains_hint,
                    " ",
                    MyRegisterState.allowed_email_domains,
                    size="1",
                    color_scheme="gray",
                ),
            ),
            rx.text(LanguageState.password),
            password_input(
                "password",
                placeholder=LanguageState.password,
                required=True,
                custom_attrs={"auto_complete": "new-password"},
                value=MyRegisterState.password,
                on_change=MyRegisterState.set_password,
                disabled=MyRegisterState.registration_in_progress,
            ),
            rx.text(LanguageState.confirm_password),
            password_input(
                "confirm_password",
                placeholder=LanguageState.confirm_password,
                required=True,
                custom_attrs={"auto_complete": "new-password"},
                value=MyRegisterState.confirm_password,
                on_change=MyRegisterState.set_confirm_password,
                disabled=MyRegisterState.registration_in_progress,
            ),
            rx.cond(
                MyRegisterState.needs_registration_code,
                rx.fragment(
                    rx.text(LanguageState.registration_code),
                    input(
                        "registration_code",
                        placeholder=LanguageState.registration_code_placeholder,
                        required=True,
                        value=MyRegisterState.registration_code,
                        on_change=MyRegisterState.set_registration_code,
                        disabled=MyRegisterState.registration_in_progress,
                        max_length=AUTH_FIELD_MAX_LENGTHS["registration_code"],
                    ),
                ),
            ),
            rx.cond(
                privacy_notice,
                rx.callout(
                    rx.hstack(
                        rx.icon("info"),
                        rx.markdown(
                            privacy_notice,
                            margin_top="0",
                            margin_bottom="0",
                            align="left",
                        ),
                        align="center",
                    ),
                    role="alert",
                    width="100%",
                ),
            ),
            rx.button(
                LanguageState.register,
                disabled=MyRegisterState.registration_in_progress,
                loading=MyRegisterState.registration_in_progress,
                width="100%",
                _hover={"cursor": "pointer"},
            ),
            rx.center(
                rx.link(LanguageState.log_in, href=routes.LOGIN),
                width="100%",
            ),
            min_width=MIN_WIDTH,
        ),
        on_submit=MyRegisterState.handle_custom_registration,
    )


def invalid_registration_token_error() -> rx.Component:
    """Error message for invalid/expired lecturer registration tokens."""
    return rx.vstack(
        rx.heading(LanguageState.register_heading, size="7"),
        rx.callout(
            LanguageState.lecturer_registration_token_invalid,
            icon="triangle_alert",
            color_scheme="red",
            role="alert",
            width="100%",
        ),
        min_width=MIN_WIDTH,
        spacing="4",
    )


def registration_success_view() -> rx.Component:
    """Shown instead of the form after a successful registration."""
    return rx.vstack(
        rx.heading(LanguageState.register_heading, size="7"),
        rx.cond(
            MyRegisterState.welcome_email_failed,
            rx.callout(
                LanguageState.successful_registration_email_failed,
                icon="triangle_alert",
                color_scheme="amber",
                role="alert",
                width="100%",
            ),
            rx.callout(
                LanguageState.successful_registration_with_email,
                icon="check",
                color_scheme="green",
                role="alert",
                width="100%",
            ),
        ),
        rx.center(
            rx.link(LanguageState.log_in, href=routes.LOGIN),
            width="100%",
        ),
        min_width=MIN_WIDTH,
        spacing="4",
    )


def register_form_wrapper() -> rx.Component:
    """Show the register form, or a message for an invalid token or a finished
    registration.
    """
    return rx.cond(
        MyRegisterState.has_invalid_registration_token,
        invalid_registration_token_error(),
        rx.cond(
            MyRegisterState.success,
            registration_success_view(),
            register_form(),
        ),
    )
