"""The login and the registration page."""

import reflex as rx
from reflex_local_auth.pages.login import LoginState
from reflex_local_auth.pages.registration import RegistrationState

from aitutor.pages.login_and_registration.components import (
    login_form,
    register_form_wrapper,
)
from aitutor.pages.navbar import with_navbar


def _auth_page(is_hydrated: bool, content: rx.Component) -> rx.Component:
    """Show ``content`` in a card with the theme's narrow container width,
    once the state is hydrated.
    """
    return rx.container(
        rx.cond(is_hydrated, rx.card(content)),
        size="2",
        margin_top="2em",
        margin_bottom="2em",
        justify_content="center",
    )


# login --------------------------------------------------------------------------------


@with_navbar()
def custom_login_page() -> rx.Component:
    """Custom login page."""
    return _auth_page(LoginState.is_hydrated, login_form())


# registration -------------------------------------------------------------------------


@with_navbar()
def custom_register_page() -> rx.Component:
    """Custom register page."""
    return _auth_page(RegistrationState.is_hydrated, register_form_wrapper())
