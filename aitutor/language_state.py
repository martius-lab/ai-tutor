# ruff: noqa D102
"""
State that returns all strings in the current language.
Every var function checks for the current language and returns the appropriate string.
The base case is English.

This class has all strings used in the frontend code. Strings that are used in the
backend code (e.g. error/success messages) are in the corresponding state class.
"""

import math
import textwrap

import reflex as rx
import aitutor.global_vars as gv

from aitutor.auth.state import SessionState, Language


def translate(language: Language, *, de: str, en: str) -> str:
    """Helper function to translate strings in the backend."""
    match language:
        case Language.DE:
            return de
        case _:
            return en


def language_from_value(value: object) -> Language:
    """Parse a language value from form data, falling back to English."""
    if isinstance(value, Language):
        return value
    try:
        return Language(str(value))
    except ValueError:
        return Language.EN


class LanguageState(SessionState):
    """State that returns all strings in the current language."""

    def translate(self, *, de: str, en: str) -> str:
        """Helper function to translate strings in the LanguageState."""
        return translate(self.language, de=de, en=en)

    # General Strings ------------------------------------------------------------------
    @rx.var
    def confirm(self) -> str:
        """Confirm string"""
        return self.translate(de="Bestätigen", en="Confirm")

    @rx.var
    def cancel(self) -> str:
        """Cancel string"""
        return self.translate(de="Abbrechen", en="Cancel")

    @rx.var
    def close(self) -> str:
        """Close string"""
        return self.translate(de="Schließen", en="Close")

    @rx.var
    def log_in(self) -> str:
        """Log in string"""
        return self.translate(de="Anmelden", en="Log in")

    @rx.var
    def register(self) -> str:
        """Register string"""
        return self.translate(de="Registrieren", en="Register")

    @rx.var
    def username(self) -> str:
        """Username string"""
        return self.translate(de="Benutzername", en="Username")

    @rx.var
    def email(self) -> str:
        """Email string"""
        return self.translate(de="E-Mail", en="Email")

    @rx.var
    def settings(self) -> str:
        """Settings string"""
        return self.translate(de="Einstellungen", en="Settings")

    @rx.var
    def delete(self) -> str:
        """Delete string"""
        return self.translate(de="Löschen", en="Delete")

    @rx.var
    def kick(self) -> str:
        """Kick/remove member string."""
        return self.translate(de="Rauswerfen", en="Kick")

    @rx.var
    def enter(self) -> str:
        """Enter/open item string."""
        return self.translate(de="Betreten", en="Enter")

    @rx.var
    def prompt(self) -> str:
        return self.translate(
            de="Prompt",
            en="Prompt",
        )

    @rx.var
    def access_denied(self) -> str:
        """Message shown when the user lacks permission to access a page."""
        return self.translate(
            de=(
                "Sie haben nicht die erforderlichen Rechte, um auf diese Seite "
                "zuzugreifen."
            ),
            en="You don't have the rights to access this page.",
        )

    # Search Bar Strings ---------------------------------------------------------------

    @rx.var
    def search_placeholder(self) -> str:
        """Search placeholder string"""
        return self.translate(de="Suche...", en="Search...")

    @rx.var
    def search_info(self) -> str:
        """General help text for the search bar."""
        return self.translate(
            de="Geben Sie Suchbegriffe ein, um in allen Feldern zu suchen.  \n"
            "Mit einem Filter suchen Sie nur in einem Feld: `filter:Begriff`, "
            'z.B. `tag:python` oder `tag:"for loop"`.  \n'
            "Mehrere Begriffe werden kombiniert: `loop tag:python`.",
            en="Type search terms to search all fields.  \n"
            "Use a filter to search only one field: `filter:term`, "
            'e.g. `tag:python` or `tag:"for loop"`.  \n'
            "Multiple terms are combined: `loop tag:python`.",
        )

    @rx.var
    def search_filters_label(self) -> str:
        """Label above the list of available filters in the search help."""
        return self.translate(de="Verfügbare Filter:", en="Available filters:")

    @rx.var
    def clear_search(self) -> str:
        """Button text to remove all search terms."""
        return self.translate(de="Alle entfernen", en="Clear all")

    @rx.var
    def search_submit(self) -> str:
        """Button text to add the typed search term."""
        return self.translate(de="Suchen", en="Search")

    # Navigation Bar Strings -----------------------------------------------------------

    @rx.var
    def home_link(self) -> str:
        """The string for the 'Home' link."""
        return self.translate(de="Startseite", en="Home")

    @rx.var
    def exercises_link(self) -> str:
        """The string for the 'Exercises' link."""
        return self.translate(de="Übungen", en="Exercises")

    @rx.var
    def submissions_link(self) -> str:
        """The string for the 'Submissions' link."""
        return self.translate(de="Abgaben", en="Submissions")

    @rx.var
    def admin_settings_link(self) -> str:
        return self.translate(de="Admin Einstellungen", en="Admin Settings")

    @rx.var
    def lectures_link(self) -> str:
        """The string for the 'Lectures' link."""
        return self.translate(de="Vorlesungen", en="Lectures")

    @rx.var
    def language_string(self) -> str:
        """The current language as a string."""
        return self.translate(de="Deutsch", en="English")

    @rx.var
    def log_out(self) -> str:
        """Log out string"""
        return self.translate(de="Abmelden", en="Log out")

    # Admin Settings Navbar Strings ---------------------------------------------------

    @rx.var
    def manage_exercises_link(self) -> str:
        """The string for the 'Manage Exercises' link."""
        return self.translate(de="Übungsverwaltung", en="Manage Exercises")

    @rx.var
    def manage_users(self) -> str:
        return self.translate(de="Benutzerverwaltung", en="Manage Users")

    @rx.var
    def reports(self) -> str:
        return self.translate(de="Meldungen", en="Reports")

    @rx.var
    def manage_prompts(self) -> str:
        return self.translate(
            de="Prompts verwalten",
            en="Manage Prompts",
        )

    @rx.var
    def configuration(self) -> str:
        return self.translate(de="Konfiguration", en="Configuration")

    @rx.var
    def token_analyzer(self) -> str:
        return self.translate(
            de="Tokenverbrauch",
            en="Token Analyzer",
        )

    # Home Page Strings ----------------------------------------------------------------

    @rx.var
    def dashboard(self) -> str:
        """The string for the 'Dashboard' heading."""
        return self.translate(de="Übersicht", en="Dashboard")

    @rx.var(initial_value="")
    def welcome_back(self) -> str:
        """Welcome back string"""
        username = self.authenticated_user.username
        return self.translate(
            de=f"Willkommen zurück, {username}!", en=f"Welcome back, {username}!"
        )

    @rx.var
    def welcome_message(self) -> str:
        """Welcome message"""
        return self.translate(
            de=(
                "Willkommen beim AI Tutor. Bitte melden Sie sich an oder "
                "registrieren Sie sich, um Ihren Fortschritt zu sehen."
            ),
            en=(
                "Welcome to the AI Tutor. Please log in or register to see "
                "your progress."
            ),
        )

    @rx.var
    def how_to_use_aitutor(self) -> str:
        """How to use AI Tutor string"""
        return self.translate(
            de="So verwenden Sie den AI Tutor", en="How To Use AI Tutor"
        )

    @rx.var
    def general_info(self) -> str:
        """General info string"""
        return self.translate(de="Allgemeine Informationen", en="General Information")

    @rx.var
    def lecture_info(self) -> str:
        """Lecture info string"""
        return self.translate(
            de="Informationen zur Vorlesung", en="Lecture Information"
        )

    @rx.var
    def open_exercises_submitted(self) -> str:
        """Open exercises submitted string"""
        return self.translate(
            de="offenen Übungen abgegeben", en="open exercises submitted"
        )

    @rx.var
    def next_deadline(self) -> str:
        """Next deadline string"""
        return self.translate(de="Nächste Frist:", en="Next Deadline:")

    @rx.var
    def no_pending_exercises(self) -> str:
        """No pending exercises string"""
        return self.translate(
            de="Keine ausstehenden Übungen", en="No pending exercises"
        )

    @rx.var
    def no_upcoming_deadlines(self) -> str:
        """No upcoming deadlines string"""
        return self.translate(
            de="Keine bevorstehenden Fristen", en="No upcoming deadlines"
        )

    @rx.var
    def impressum(self) -> str:
        """Impressum string"""
        return self.translate(de="Impressum", en="Impressum")

    @rx.var
    def privacy_notice(self) -> str:
        """Datenschutzerklärung string"""
        return self.translate(de="Datenschutzerklärung", en="Privacy Notice")

    @rx.var
    def privacy_notice_short(self) -> str:
        """Short Datenschutzerklärung string"""
        return self.translate(
            de="Datenschutzerklärung Kurzfassung",
            en="Privacy Notice Summary",
        )

    # Exercise Page Strings ------------------------------------------------------------

    @rx.var
    def deadline(self) -> str:
        """Deadline string"""
        return self.translate(de="Frist:", en="Deadline:")

    @rx.var
    def time_left(self) -> str:
        """Time left string"""
        return self.translate(de="Verbleibende Zeit:", en="Time left:")

    @rx.var
    def last_submit(self) -> str:
        """Last submit string"""
        return self.translate(de="Zuletzt abgegeben: ", en="Last submit: ")

    @rx.var
    def deadline_has_passed(self) -> str:
        """Deadline has passed string"""
        return self.translate(de="Frist ist abgelaufen", en="deadline has passed")

    @rx.var
    def open_deadline(self) -> str:
        """Open deadline string"""
        return self.translate(de="Offene Frist", en="Open Deadline")

    @rx.var
    def no_deadline(self) -> str:
        """No deadline string"""
        return self.translate(de="Keine Frist", en="No Deadline")

    @rx.var
    def closed_deadline(self) -> str:
        """Closed deadline string"""
        return self.translate(de="Frist abgelaufen", en="Closed Deadline")

    @rx.var
    def no_exercises_available(self) -> str:
        """No exercises available string"""
        return self.translate(
            de="Keine Übungen verfügbar",
            en="No exercises available",
        )

    @rx.var
    def show_submitted_exercises(self) -> str:
        return self.translate(
            de="Abgegebene Übungen anzeigen",
            en="Show submitted exercises",
        )

    @rx.var
    def show_closed_exercises(self) -> str:
        return self.translate(
            de="Abgelaufene Übungen anzeigen",
            en="Show closed exercises",
        )

    # Chat Page Strings ----------------------------------------------------------------

    @rx.var
    def view_your_submission(self) -> str:
        """View your submission string"""
        return self.translate(
            de="Sehen Sie sich Ihre Abgabe an", en="View your submitted conversation"
        )

    @rx.var
    def reset_conversation(self) -> str:
        """Reset conversation string"""
        return self.translate(de="Chat zurücksetzen", en="Reset chat")

    @rx.var
    def reset_string(self) -> str:
        """Reset string"""
        return self.translate(de="Zurücksetzen", en="Reset")

    @rx.var
    def reset_info_message_submitted(self) -> str:
        """Reset info message string"""
        return self.translate(
            de=(
                "Möchten Sie den Chat wirklich zurücksetzen? "
                + "(Dies löscht Ihre Abgabe nicht.)"
            ),
            en=(
                "Are you sure you want to reset the conversation? "
                + "(This will not delete your submission.)"
            ),
        )

    @rx.var
    def reset_info_message_not_submitted(self) -> str:
        """Reset info message string"""
        return self.translate(
            de="Möchten Sie den Chat wirklich zurücksetzen?",
            en="Are you sure you want to reset the conversation?",
        )

    @rx.var
    def submit(self) -> str:
        """Submit string"""
        return self.translate(de="Abgeben", en="Submit")

    @rx.var
    def check_conversation(self) -> str:
        """Check conversation string"""
        return self.translate(de="Konversation überprüfen", en="Check conversation")

    @rx.var
    def check(self) -> str:
        """Check string"""
        return self.translate(de="Überprüfen", en="Check")

    @rx.var
    def check_conversation_info(self) -> str:
        """Check conversation info string"""
        return self.translate(
            de="Sind Sie mit der Übung fertig und möchten Ihre "
            "Konversation überprüfen?",
            en="Are you done with the exercise and want to check your conversation?",
        )

    @rx.var
    def not_submitted_yet(self) -> str:
        """Not submitted yet string"""
        return self.translate(
            de="Noch nicht abgegeben",
            en="Not submitted yet",
        )

    @rx.var
    def cannot_submit_anymore_info(self) -> str:
        """Cannot submit anymore info string"""
        return self.translate(
            de="Dieser Chat kann nicht mehr abgegeben werden. "
            "Die Frist ist abgelaufen.",
            en="This chat can no longer be submitted. The deadline has passed.",
        )

    @rx.var
    def cannot_submit_anymore_info_mobile(self) -> str:
        """Cannot submit anymore info string for mobile"""
        return self.translate(
            de="Die Frist ist abgelaufen.",
            en="Deadline passed.",
        )

    @rx.var
    def deadline_has_passed_info(self) -> str:
        """Deadline has passed info string"""
        return self.translate(
            de="Die Frist für diese Übung ist abgelaufen.",
            en="The deadline for this exercise has passed.",
        )

    @rx.var
    def edit_last_message(self) -> str:
        """Edit last message string"""
        return self.translate(
            de="Letzte Nachricht bearbeiten",
            en="Edit last message",
        )

    @rx.var
    def edit_last_message_info(self) -> str:
        """Edit last message info string"""
        return self.translate(
            de="Möchten Sie diese Nachricht löschen und "
            "in das Eingabefeld verschieben?",
            en="Do you want to delete this message and move it to the input field?",
        )

    @rx.var
    def your_answer(self) -> str:
        """Your answer string"""
        return self.translate(
            de="Ihre Antwort",
            en="Your answer",
        )

    @rx.var
    def token_limit_message(self) -> str:
        return self.translate(
            de="Die maximale Anzahl an Tokens für diese Übung wurde erreicht. Sie können keine weiteren Nachrichten senden oder Überprüfungen durchführen.",
            en="Your token limit has been reached for this exercise. You cannot send more messages or run checks.",
        )

    @rx.var
    def token_warning_message(self) -> str:
        return self.translate(
            de="Token-Nutzungswarnung: Ihre aktuelle Token-Nutzung für diese Übung beträgt ",
            en="Token usage warning: Your current token usage for this exercise is ",
        )

    @rx.var
    def token_warning_message_mobile(self) -> str:
        return self.translate(
            de="Token-Nutzungswarnung: ",
            en="Token usage warning: ",
        )

    # Finished View Page Strings -------------------------------------------------------

    @rx.var
    def delete_submission(self) -> str:
        """Delete submission string"""
        return self.translate(de="Abgabe löschen", en="Delete submission")

    @rx.var
    def delete_submission_info(self) -> str:
        """Delete submission info string"""
        return self.translate(
            de="Möchten Sie Ihre Abgabe wirklich löschen?",
            en="Are you sure you want to delete your submision?",
        )

    @rx.var
    def submitted_chat(self) -> str:
        """submitted chat string"""
        return self.translate(de="Abgegebener Chat für:", en="Submitted chat for:")  #

    @rx.var
    def user(self) -> str:
        """User string"""
        return self.translate(de="Benutzer", en="User")

    @rx.var
    def exercise(self) -> str:
        """Exercise string"""
        return self.translate(de="Übung", en="Exercise")

    @rx.var
    def tags(self) -> str:
        """Tags string"""
        return self.translate(de="Tags", en="Tags")

    @rx.var
    def submission(self) -> str:
        """Submission string"""
        return self.translate(de="Abgabe", en="Submission")

    # Submission Page Strings --------------------------------------------------------

    @rx.var
    def token_limit_reached(self) -> str:
        """Submission string"""
        return self.translate(de="Token-Limit erreicht", en="Token limit reached")

    # Finished View Tutor Page Strings -----------------------------------------------

    @rx.var
    def submitted_chat_tutor(self) -> str:
        """Submitted chat string"""
        return self.translate(de="Abgegebener Chat", en="Submitted chat")

    # Token Analyzer Page Strings ------------------------------------------------------

    @rx.var
    def rank(self) -> str:
        return self.translate(de="Rang", en="Rank")

    @rx.var
    def view(self) -> str:
        return self.translate(de="Ansicht", en="View")

    @rx.var
    def user_stats(self) -> str:
        return self.translate(de="Benutzer-Statistik", en="User Stats")

    @rx.var
    def exercise_stats(self) -> str:
        return self.translate(de="Übungs-Statistik", en="Exercise Stats")

    @rx.var
    def user_rank(self) -> str:
        return self.translate(de="Benutzer-Rang", en="User Rank")

    @rx.var
    def exercise_rank(self) -> str:
        return self.translate(de="Übungs-Rang", en="Exercise Rank")

    @rx.var
    def search_filter_placeholder(self) -> str:
        return self.translate(de="Zum Suchen tippen...", en="Type to search...")

    @rx.var
    def all_option(self) -> str:
        return self.translate(de="Alle", en="All")

    @rx.var
    def token_usage(self) -> str:
        return self.translate(de="Token-Nutzung", en="Token Usage")

    @rx.var
    def total_tokens(self) -> str:
        return self.translate(de="Gesamt-Tokens", en="Total Tokens")

    # Manage Exercises Page Strings ----------------------------------------------------

    @rx.var
    def exercise_count_info(self) -> str:
        return self.translate(
            de="Anzahl der Übungen mit diesem Tag",
            en="Number of exercises with this tag",
        )

    @rx.var
    def delete_tag(self) -> str:
        return self.translate(de="Tag löschen", en="Delete tag")

    @rx.var
    def delete_tag_info(self) -> str:
        return self.translate(
            de="Möchten Sie dieses Tag wirklich löschen? "
            "Das Tag wird von allen Übungen entfernt.",
            en="Are you sure you want to delete this tag? "
            "The tag will be removed from all exercises.",
        )

    @rx.var
    def rename_tag(self) -> str:
        return self.translate(de="Tag umbenennen", en="Rename tag")

    @rx.var
    def edit_tags(self) -> str:
        return self.translate(de="Tags bearbeiten", en="Edit Tags")

    @rx.var
    def import_exercises(self) -> str:
        return self.translate(de="Übungen importieren", en="Import Exercises")

    @rx.var
    def import_(self) -> str:
        return self.translate(de="Importieren", en="Import")

    @rx.var
    def exercises_upload_info(self) -> str:
        return self.translate(
            de="Drag & Drop oder klicken, um aus dem Dateisystem auszuwählen "
            "(JSON-Format erwartet).",
            en="Drag and drop or click to select from file system "
            "(JSON format expected).",
        )

    @rx.var
    def new_tag(self) -> str:
        """Create new tag string"""
        return self.translate(de="Neues Tag", en="New tag")

    @rx.var
    def tagname(self) -> str:
        """Name string"""
        return self.translate(de="Tag Name", en="tagname")

    @rx.var
    def add_tag(self) -> str:
        """Add tag string"""
        return self.translate(de="Tag hinzufügen", en="Add tag")

    @rx.var
    def delete_exercise(self) -> str:
        """Delete exercise string"""
        return self.translate(de="Übung löschen", en="Delete exercise")

    @rx.var
    def delete_exercise_info(self) -> str:
        """Delete exercise info string"""
        return self.translate(
            de="Möchten Sie diese Übung wirklich löschen? "
            "Alle Abgaben für diese Übung werden auch gelöscht. "
            "Das kann nicht rückgängig gemacht werden.",
            en="Are you sure you want to delete this exercise? "
            "All submissions for this exercise will be deleted too. "
            "This cannot be undone.",
        )

    @rx.var
    def exercise_hidden_hover_info(self) -> str:
        """Exercise hidden hover info string"""
        return self.translate(
            de="Übung wird bis zum Veröffentlichungsdatum automatisch ausgeblendet.",
            en="Exercise is automatically hidden until its release date.",
        )

    @rx.var
    def description(self) -> str:
        """Description string"""
        return self.translate(de="Beschreibung", en="Description")

    @rx.var
    def editing_period(self) -> str:
        """Editing period string"""
        return self.translate(de="Bearbeitungszeitraum", en="Editing period")

    @rx.var
    def add_exercise(self) -> str:
        """Add exercise string"""
        return self.translate(de="Übung Hinzufügen", en="Add Exercise")

    @rx.var
    def add_exercise_description(self) -> str:
        """Add exercise description string"""
        return self.translate(
            de="Fügen Sie eine neue Übung für die Studenten hinzu",
            en="add a new exercise for the students",
        )

    @rx.var
    def edit_exercise(self) -> str:
        """Edit exercise string"""
        return self.translate(de="Übung bearbeiten", en="Edit exercise")

    @rx.var
    def edit_exercise_description(self) -> str:
        """Edit exercise description string"""
        return self.translate(
            de="Bereits vorhandene Übung bearbeiten",
            en="Edit already existing exercise",
        )

    @rx.var
    def add_lesson_context_pdf(self) -> str:
        """Add lesson context pdf string"""
        return self.translate(
            de="Aufgabenkontext (PDF) hinzufügen:",
            en="Add lesson context (PDF):",
        )

    @rx.var
    def select_file(self) -> str:
        """Select file string"""
        return self.translate(de="Datei auswählen", en="Select file")

    @rx.var
    def pdf_upload_info(self) -> str:
        """PDF upload info string"""
        return self.translate(
            de="Drag & Drop oder auf den Button klicken, um auszuwählen",
            en="Drag and drop or click the button to select",
        )

    @rx.var
    def last_uploaded_file(self) -> str:
        """Last uploaded file string"""
        return self.translate(
            de="Zuletzt hochgeladene Datei:",
            en="Last uploaded file:",
        )

    @rx.var
    def select_prompt(self) -> str:
        """Select prompt string"""
        return self.translate(de="Prompt auswählen", en="Select prompt")

    @rx.var
    def select_tags(self) -> str:
        return self.translate(de="Tags auswählen", en="Select tags")

    @rx.var
    def title(self) -> str:
        """Title string"""
        return self.translate(de="Titel", en="Title")

    @rx.var
    def exercise_title_placeholder(self) -> str:
        """Exercise title placeholder string"""
        return self.translate(
            de="Titel der Übung",
            en="Exercise title",
        )

    @rx.var
    def description_placeholder(self) -> str:
        """Description placeholder string"""
        return self.translate(
            de="Beschreibung der Übung. Dies ist die erste Nachricht, "
            "die der Student im Chat sieht.",
            en="Describe the task here. This is the first message "
            "the student sees in the chat.",
        )

    @rx.var
    def lesson_context(self) -> str:
        """Lesson context string"""
        return self.translate(de="Aufgabenkontext:", en="Lesson context:")

    @rx.var
    def lesson_context_placeholder(self) -> str:
        """Lesson context placeholder string"""
        return self.translate(
            de="Fügen Sie hier den Aufgabenkontext hinzu. Der Kontext hilft der KI zu "
            "beurteilen, ob die Antwort des Studenten ausreichend ist.",
            en="Add lesson context here. The context helps the AI to assess whether "
            "the student's answer is sufficient.",
        )

    @rx.var
    def hide_exercise(self) -> str:
        """Hide exercises string"""
        return self.translate(de="Übung ausblenden:", en="Hide exercise:")

    @rx.var
    def activate_deadline(self) -> str:
        """Activate deadline string"""
        return self.translate(de="Frist aktivieren:", en="Activate deadline:")

    @rx.var
    def days_to_complete(self) -> str:
        """Days to complete string"""
        return self.translate(de="Tage zur Bearbeitung:", en="Days to complete:")

    @rx.var
    def timezone(self) -> str:
        """Timezone string"""
        return self.translate(de="Zeitzone: ", en="Timezone: ")

    @rx.var
    def add(self) -> str:
        return self.translate(de="Hinzufügen", en="Add")

    @rx.var
    def save_changes(self) -> str:
        return self.translate(de="Änderungen speichern", en="Save changes")

    @rx.var
    def delete_selected_info(self) -> str:
        """Confirmation message for 'delete selected'"""
        return self.translate(
            de="Sind sie sicher, dass sie alle markierten Aufgaben löschen wollen? "
            "Alle Abgaben für diese Aufgaben werden auch gelöscht. "
            "Das kann nicht rückgängig gemacht werden.",
            en="Are you sure you want to delete all selected exercises? "
            "All submissions for these exercises will be deleted too. "
            "This cannot be undone.",
        )

    @rx.var
    def export(self) -> str:
        return self.translate(de="Exportieren", en="Export")

    # Login and Registration Page Strings ----------------------------------------------

    @rx.var
    def login_heading(self) -> str:
        """Login heading string"""
        return self.translate(
            de="Melden Sie sich in Ihrem Konto an", en="Log in to your Account"
        )

    @rx.var
    def password(self) -> str:
        """Password string"""
        return self.translate(de="Passwort", en="Password")

    @rx.var
    def register_heading(self) -> str:
        """Register heading string"""
        return self.translate(de="Erstellen Sie ein Konto", en="Create an account")

    @rx.var
    def confirm_password(self) -> str:
        """Confirm password string"""
        return self.translate(de="Passwort bestätigen", en="Confirm Password")

    @rx.var
    def successful_registration_with_email(self) -> str:
        """Successful registration string, asking the user to confirm the address."""
        return self.translate(
            de=(
                "Registrierung erfolgreich.  Wir haben Ihnen eine E-Mail mit einem"
                " Bestätigungslink gesendet.  Bitte öffnen Sie diesen Link, um Ihr Konto"
                " zu aktivieren.  Erst danach können Sie sich anmelden.  Bitte prüfen Sie"
                " gegebenenfalls auch Ihren Spam-Ordner."
            ),
            en=(
                "Registration successful.  We have sent you an email containing a"
                " confirmation link.  Please open that link to activate your account."
                "  Only then you will be able to log in.  If you cannot find the email,"
                " please also check your spam folder."
            ),
        )

    @rx.var
    def successful_registration_email_failed(self) -> str:
        """Registration succeeded, but the confirmation mail could not be sent."""
        return self.translate(
            de=(
                "Ihr Konto wurde erstellt, aber die E-Mail mit dem Bestätigungslink"
                " konnte nicht gesendet werden.  Ohne Bestätigung Ihrer E-Mail-Adresse"
                " können Sie sich nicht anmelden.  Bitte versuchen Sie, sich anzumelden"
                " - auf der Anmeldeseite können Sie die E-Mail erneut anfordern."
            ),
            en=(
                "Your account was created, but the email containing the confirmation"
                " link could not be sent.  You cannot log in until your email address"
                " is confirmed.  Please try to log in - on the login page you can"
                " request the email again."
            ),
        )

    @rx.var
    def login_email_not_verified(self) -> str:
        """Shown when the credentials are correct but the address is not confirmed."""
        return self.translate(
            de=(
                "Ihre E-Mail-Adresse ist noch nicht bestätigt.  Bitte öffnen Sie den"
                " Bestätigungslink, den wir Ihnen per E-Mail gesendet haben (bitte"
                " prüfen Sie gegebenenfalls auch Ihren Spam-Ordner).  Ist der Link"
                " abgelaufen, können Sie sich hier einen neuen zusenden lassen."
            ),
            en=(
                "Your email address has not been confirmed yet.  Please open the"
                " confirmation link we sent you by email (if you cannot find it,"
                " please also check your spam folder).  If the link has expired, you"
                " can have a new one sent to you here."
            ),
        )

    @rx.var
    def resend_verification_email(self) -> str:
        """Label of the button that sends a new verification mail."""
        return self.translate(
            de="Bestätigungs-E-Mail erneut senden",
            en="Resend confirmation email",
        )

    @rx.var
    def registration_code(self) -> str:
        """Registration Code string"""
        return self.translate(de="Registrierungscode", en="Registration code")

    @rx.var
    def registration_code_placeholder(self) -> str:
        """Registration code placeholder string"""
        return self.translate(
            de="Sie bekommen diesen Code von Ihrer Dozentin/Ihrem Dozenten",
            en="You get this code from your lecturer",
        )

    @rx.var
    def allowed_email_domains_hint(self) -> str:
        """Hint below the email field listing the allowed domains."""
        return self.translate(
            de="Nur Adressen dieser Domains sind erlaubt:",
            en="Only addresses of these domains are allowed:",
        )

    # Email Verification Page Strings --------------------------------------------------

    @rx.var
    def verify_email_heading(self) -> str:
        """Heading of the page that confirms an email address."""
        return self.translate(
            de="E-Mail-Adresse bestätigen", en="Confirm email address"
        )

    @rx.var
    def verify_email_success(self) -> str:
        """The address was confirmed by opening the link."""
        return self.translate(
            de=(
                "Vielen Dank, Ihre E-Mail-Adresse wurde bestätigt.  Sie können sich"
                " jetzt anmelden."
            ),
            en=(
                "Thank you, your email address has been confirmed.  You can log in now."
            ),
        )

    @rx.var
    def verify_email_already_confirmed(self) -> str:
        """The link had been opened before (possibly by a mail scanner)."""
        return self.translate(
            de=(
                "Diese E-Mail-Adresse wurde bereits bestätigt.  Sie können sich"
                " anmelden."
            ),
            en="This email address has already been confirmed.  You can log in.",
        )

    @rx.var
    def verify_email_expired(self) -> str:
        """The link is too old to be used."""
        return self.translate(
            de=(
                "Dieser Bestätigungslink ist abgelaufen.  Bitte versuchen Sie, sich"
                " anzumelden - auf der Anmeldeseite können Sie sich einen neuen Link"
                " zusenden lassen."
            ),
            en=(
                "This confirmation link has expired.  Please try to log in - on the"
                " login page you can have a new link sent to you."
            ),
        )

    @rx.var
    def verify_email_invalid(self) -> str:
        """The link does not belong to any known token."""
        return self.translate(
            de=(
                "Dieser Bestätigungslink ist ungültig.  Möglicherweise wurde er durch"
                " einen neueren ersetzt.  Bitte prüfen Sie, ob Sie den Link aus der"
                " neuesten E-Mail verwendet haben, oder lassen Sie sich auf der"
                " Anmeldeseite einen neuen zusenden."
            ),
            en=(
                "This confirmation link is not valid.  It may have been replaced by a"
                " newer one.  Please check whether you used the link from the most"
                " recent email, or have a new one sent to you on the login page."
            ),
        )

    @rx.var
    def verify_email_error(self) -> str:
        """The token is fine but the account it belongs to is broken."""
        return self.translate(
            de=(
                "Die E-Mail-Adresse konnte wegen eines Fehlers nicht bestätigt werden."
                "  Bitte wenden Sie sich an das AI Tutor Team."
            ),
            en=(
                "The email address could not be confirmed due to an error.  Please"
                " contact the AI Tutor team."
            ),
        )

    # Manage Users Page Strings --------------------------------------------------------

    @rx.var
    def edit_user(self) -> str:
        return self.translate(de="Benutzer bearbeiten", en="Edit User")

    @rx.var
    def role(self) -> str:
        return self.translate(de="Rolle", en="Role")

    @rx.var
    def enabled(self) -> str:
        return self.translate(de="Aktiviert", en="Enabled")

    @rx.var
    def email_verified(self) -> str:
        """Column header / badge for the email verification state."""
        return self.translate(de="Bestätigt", en="Verified")

    @rx.var
    def email_not_verified(self) -> str:
        """Badge for users who did not confirm their email address yet."""
        return self.translate(de="Nicht bestätigt", en="Not confirmed")

    @rx.var
    def email_change_pending(self) -> str:
        """Badge for users whose new email address still has to be confirmed."""
        return self.translate(
            de="Adressänderung ausstehend", en="Address change pending"
        )

    @rx.var
    def email_change_pending_description(self) -> str:
        """Followed by the (old) address that stays in use until the new one is confirmed."""
        return self.translate(
            de="Bis zur Bestätigung der neuen Adresse gilt weiterhin die bisherige:",
            en="Until the new address is confirmed, the previous one remains in use:",
        )

    @rx.var
    def email_change_pending_tooltip(self) -> str:
        """Followed by the new address that still has to be confirmed."""
        return self.translate(
            de="Bestätigt, aber eine Änderung auf diese Adresse ist noch unbestätigt:",
            en="Verified, but a change to this address is not confirmed yet:",
        )

    @rx.var
    def created_at(self) -> str:
        """Label for the time an account was created."""
        return self.translate(de="Erstellt", en="Created")

    @rx.var
    def last_login_at(self) -> str:
        """Label for the time of the last login of a user."""
        return self.translate(de="Letzte Anmeldung", en="Last login")

    @rx.var
    def new_password(self) -> str:
        return self.translate(de="Neues Passwort", en="New Password")

    @rx.var
    def new_password_placeholder(self) -> str:
        return self.translate(
            de="Leer lassen, um Passwort nicht zu ändern.",
            en="Leave empty to keep current password",
        )

    @rx.var
    def save(self) -> str:
        return self.translate(de="Speichern", en="Save")

    @rx.var
    def edit(self) -> str:
        return self.translate(de="Bearbeiten", en="Edit")

    @rx.var
    def delete_user(self) -> str:
        return self.translate(de="Benutzer löschen:", en="Delete user:")

    @rx.var
    def delete_user_description(self) -> str:
        return self.translate(
            de="Alle Übungen und Abgaben dieses Benutzers werden ebenfalls gelöscht. Dies kann nicht rückgängig gemacht werden!",
            en="All exercises and submissions of this user will also be deleted.  This cannot be undone!",
        )

    @rx.var
    def permissions(self) -> str:
        return self.translate(de="Berechtigungen", en="Permissions")

    @rx.var
    def admin_permission(self) -> str:
        return self.translate(de="Admin", en="Admin")

    @rx.var
    def maintainer_permission(self) -> str:
        return self.translate(de="Maintainer", en="Maintainer")

    @rx.var
    def lecturer_permission(self) -> str:
        return self.translate(de="Lecturer", en="Lecturer")

    # user settings --------------------------------------------------------------------

    @rx.var
    def user_settings(self) -> str:
        return self.translate(de="Benutzereinstellungen", en="User Settings")

    @rx.var
    def change_password(self) -> str:
        return self.translate(de="Passwort ändern", en="Change Password")

    @rx.var
    def current_password(self) -> str:
        return self.translate(de="Aktuelles Passwort", en="Current Password")

    # configuration page ---------------------------------------------------------------

    @rx.var
    def general_settings(self) -> str:
        return self.translate(de="Allgemeine Einstellungen", en="General Settings")

    @rx.var
    def unsaved_changes_info(self) -> str:
        return self.translate(
            de="Sie haben ungespeicherte Änderungen.",
            en="You have unsaved changes.",
        )

    @rx.var
    def registration_code_info(self) -> str:
        return self.translate(
            de=(
                "Code der für die Registrierung eines Kontos erforderlich ist."
                "  Leer lassen, um die Registrierung ohne Code zu ermöglichen."
            ),
            en=(
                "Code that is required to register an account.  Leave empty to allow"
                " registration without a code."
            ),
        )

    @rx.var
    def allowed_email_domains(self) -> str:
        return self.translate(
            de="Erlaubte E-Mail-Domains",
            en="Allowed email domains",
        )

    @rx.var
    def allowed_email_domains_info(self) -> str:
        return self.translate(
            de=(
                "Liste der erlaubten E-Mail-Domains, getrennt durch Kommas, z. B."
                " 'uni-tuebingen.de, example.com' (Subdomains eingeschlossen)."
                "  Leer lassen, um alle Domains zu erlauben.  Betrifft nur neue"
                " Registrierungen."
            ),
            en=(
                "List of allowed email domains, separated by commas, e.g."
                " 'uni-tuebingen.de, example.com' (subdomains included).  Leave empty"
                " to allow all domains.  Only affects new registrations."
            ),
        )

    @rx.var
    def invalid_email_domains_hint(self) -> str:
        return self.translate(
            de="Ungültige Domains!",
            en="Invalid domains!",
        )

    @rx.var
    def response_ai_model(self) -> str:
        return self.translate(de="Antwort KI-Modell", en="Response AI Model")

    @rx.var
    def openai_api_model_info(self) -> str:
        return self.translate(
            de="""
Für Infos zu verfügbaren Modellen, bitte bei \
[openai](https://platform.openai.com/docs/models) nachschauen.  \n\
Der Modellname muss genau richtig eingegeben werden. Der korrekte Name \
lässt sich im Abschnitt `Snapshots` des jeweiligen Modells finden.  \n\
Beispiel: `gpt-4.1-mini`.  \n\
Bitte nach Änderung des Modells den Chat auf Funktionalität testen.
""",
            en="""
For info on available models, please refer to \
[openai](https://platform.openai.com/docs/models).  \n\
The model name must be entered exactly correctly. The correct name \
can be found in the `Snapshots` section of the respective model.  \n\
Example: `gpt-4.1-mini`.  \n\
Please test the chat for functionality after changing the model.
""",
        )

    @rx.var
    def response_ai_model_info(self) -> str:
        return self.translate(
            de=f"Das KI-Modell, welches im Chat antwortet.  \n\
            {self.openai_api_model_info}",
            en=f"The AI model that responds in the chat.  \n\
                {self.openai_api_model_info}",
        )

    @rx.var
    def check_ai_model(self) -> str:
        return self.translate(de="Überprüfungs-KI-Modell", en="Check AI Model")

    @rx.var
    def level_ai_model(self) -> str:
        return self.translate(de="Level AI Modell", en="Level AI Model")

    @rx.var
    def level_ai_model_info(self) -> str:
        return self.translate(
            de=(
                "Das KI Modell für Level AI: Konzepterstellung, Diagnose und "
                f"Antworten im Chat.  \n{self.openai_api_model_info}"
            ),
            en=(
                "The AI model for Level AI: concept generation, diagnosis, and "
                f"chat responses.  \n{self.openai_api_model_info}"
            ),
        )

    @rx.var
    def check_ai_model_info(self) -> str:
        return self.translate(
            de=f"Das KI-Modell, welches die Konversation überprüft.  \n\
                {self.openai_api_model_info}",
            en=f"The AI model that checks the conversation.  \n\
                {self.openai_api_model_info}",
        )

    @rx.var
    def check_conversation_prompt(self) -> str:
        return self.translate(
            de="Konversations-Überprüfungs-Prompt", en="Check Conversation Prompt"
        )

    @rx.var
    def how_to_use_text(self) -> str:
        return self.translate(
            de="How To Use Information",
            en="How To Use Information",
        )

    @rx.var
    def general_info_text(self) -> str:
        return self.translate(
            de="Allgemeine Informationen",
            en="General Information",
        )

    @rx.var
    def lecture_info_text(self) -> str:
        return self.translate(
            de="Informationen zur Vorlesung",
            en="Lecture Information",
        )

    @rx.var
    def info_texts_info(self) -> str:
        return self.translate(
            de="Diese Informationen werden auf der Startseite angezeigt. Wenn sie "
            "dieses Feld leer lassen, dann wird dieser Info Abschnitt nicht angezeigt. "
            "Der Text wird im Markdown-Format dargestellt.",
            en="These informations are shown on the home page. If you leave this "
            "field empty, this info section will not be displayed. "
            "The text is rendered in markdown format.",
        )

    @rx.var
    def impressum_info(self) -> str:
        return self.translate(
            de="Das Impressum soll die gesetzlich vorgeschriebenen Informationen über "
            "den Verantwortlichen der Webseite enthalten. "
            "Der Text wird im Markdown-Format dargestellt.",
            en="The impressum should contain the legally required information about "
            "the person responsible for the website. "
            "The text is rendered in markdown format.",
        )

    @rx.var
    def discard_changes(self) -> str:
        return self.translate(
            de="Änderungen verwerfen",
            en="Discard changes",
        )

    @rx.var
    def prompt_variables_info(self) -> str:
        return self.translate(
            de="Sie können in Ihrem Prompt folgende Variablen verwenden: "
            "{title}, {description}, {lesson_context}. "
            "Die Variablen werden in der Übungsverwaltung gesetzt.",
            en="You can use the following variables in your prompt: "
            "{title}, {description}, {lesson_context}. "
            "The variables are set in the exercise management.",
        )

    @rx.var
    def add_prompt(self) -> str:
        return self.translate(
            de="Prompt hinzufügen",
            en="Add Prompt",
        )

    @rx.var
    def prompt_name(self) -> str:
        return self.translate(
            de="Prompt Name",
            en="Prompt Name",
        )

    @rx.var
    def delete_prompt(self) -> str:
        return self.translate(
            de="Prompt löschen",
            en="Delete Prompt",
        )

    @rx.var
    def delete_prompt_description(self) -> str:
        return self.translate(
            de="Möchten Sie diesen Prompt wirklich löschen? Der Prompt wird in "
            "existierenden Übungen durch den ausgewählten Ersatzprompt ersetzt.",
            en="Are you sure you want to delete this prompt? The prompt will be "
            "replaced in existing exercises by the selected replacement prompt.",
        )

    @rx.var
    def replacement_prompt(self) -> str:
        return self.translate(
            de="Ersatzprompt",
            en="Replacement Prompt",
        )

    @rx.var
    def prompt_name_placeholder(self) -> str:
        return self.translate(
            de="Einzigartiger Prompt Name",
            en="Unique prompt name",
        )

    @rx.var
    def mark_as_default_prompt(self) -> str:
        return self.translate(
            de="Als Standard Prompt markieren",
            en="Mark as default prompt",
        )

    @rx.var
    def default_prompt(self) -> str:
        return self.translate(
            de="Standard Prompt",
            en="Default prompt",
        )

    @rx.var
    def default_prompt_hover(self) -> str:
        return self.translate(
            de="Der Standard Prompt wird beim Hinzufügen einer Übung automatisch vorausgewählt, was Ihnen Zeit spart.",
            en="The default prompt will be automatically pre-selected when adding an exercise, saving you time.",
        )

    @rx.var
    def exercise_token_limit(self) -> str:
        return self.translate(
            de="Token-Limit pro Übung",
            en="Token limit per exercise",
        )

    @rx.var
    def exercise_token_limit_info(self) -> str:
        return self.translate(
            de=(
                "Maximale Anzahl von Tokens, die ein Nutzer für eine einzelne Übung "
                "verwenden darf. Bei Erreichen des Limits sind keine weiteren "
                "Nachrichten oder Checks möglich."
            ),
            en=(
                "Maximum number of tokens a user can spend on a single exercise. "
                "Once the limit is reached, no more messages or checks are allowed."
            ),
        )

    @rx.var
    def banner_message(self) -> str:
        return self.translate(
            en="Banner message",
            de="Banner-Nachricht",
        )

    @rx.var
    def banner_message_type(self) -> str:
        return self.translate(
            en="Banner type",
            de="Art des Banners",
        )

    @rx.var
    def banner_section_title(self) -> str:
        return self.translate(
            en="Announcement Banner",
            de="Ankündigungs-Banner",
        )

    @rx.var
    def banner_is_open_label(self) -> str:
        return self.translate(
            en="Show Banner",
            de="Banner anzeigen",
        )

    @rx.var
    def banner_section_info(self) -> str:
        return self.translate(
            en="Configure a site-wide announcement banner visible to all users. The message is in markdown format.",
            de="Konfigurieren Sie einen seitenweiten Ankündigungsbanner, der für alle Benutzer sichtbar ist. Der Text wird im Markdown-Format dargestellt.",
        )

    @rx.var
    def banner_message_required_error(self) -> str:
        return self.translate(
            en="Banner message cannot be empty when banner is enabled.",
            de="Der Banner-Text darf nicht leer sein, wenn der Banner aktiviert ist.",
        )

    @rx.var
    def lecturer_registration_token_management(self) -> str:
        return self.translate(
            de="Registrierungstokens für Dozenten",
            en="Registration Tokens for Lecturers",
        )

    @rx.var
    def lecturer_registration_token_management_info(self) -> str:
        return self.translate(
            de=(
                "Mit dem Token können Benutzerkonten registriert werden, "
                "die direkt die Berechtigung 'LECTURER' haben."
            ),
            en=(
                "With the token, users can register accounts which directly "
                "have the 'LECTURER' permission."
            ),
        )

    @rx.var
    def token(self) -> str:
        return self.translate(de="Token", en="Token")

    @rx.var
    def expires_at(self) -> str:
        return self.translate(de="Gültig bis", en="Expires at")

    @rx.var
    def expired(self) -> str:
        return self.translate(de="abgelaufen", en="expired")

    @rx.var
    def copy_link(self) -> str:
        return self.translate(de="Link kopieren", en="Copy link")

    @rx.var
    def delete_token_description(self) -> str:
        return self.translate(
            de="Registrierungstoken löschen?",
            en="Delete registration token?",
        )

    @rx.var
    def registration_with_lecturer_token_info(self) -> str:
        return self.translate(
            de="Registrierung als Dozent/-in",
            en="Registration as lecturer",
        )

    @rx.var
    def lecturer_registration_token_dialog_title(self) -> str:
        return self.translate(
            de="Neues Registrierungstoken für Dozenten erstellen",
            en="Create new registration token for lecturers",
        )

    @rx.var
    def lecturer_registration_token_invalid(self) -> str:
        return self.translate(
            de="Ungültiges oder abgelaufenes Registrierungstoken für Dozenten",
            en="Invalid or expired lecturer registration token.",
        )

    # Report Strings -------------------------------------------------------------------

    @rx.var
    def status(self) -> str:
        return self.translate(de="Status", en="Status")

    @rx.var
    def report_conversation(self) -> str:
        return self.translate(de="Konversation melden", en="Report conversation")

    @rx.var
    def report_problematic_chat(self) -> str:
        return self.translate(
            de="Problematischen Chat melden", en="Report problematic chat"
        )

    @rx.var
    def report_placeholder(self) -> str:
        return self.translate(
            de="Melde hier Probleme wie eine unfaire Bewertung durch die KI, fehlerhafte Inhalte, unangemessene Antworten oder sonstige Auffälligkeiten...",
            en="Report issues here, such as unfair AI evaluations, incorrect content, inappropriate responses, or any other concerns...",
        )

    @rx.var
    def report_view(self) -> str:
        return self.translate(de="Anschauen", en="View")

    @rx.var
    def report_seen_tooltip(self) -> str:
        return self.translate(
            de="Dieser Bericht wurde gesehen", en="This report was seen"
        )

    @rx.var
    def report_not_seen_tooltip(self) -> str:
        return self.translate(
            de="Dieser Bericht wurde nicht gesehen", en="This report was not seen"
        )

    @rx.var
    def report_view_tooltip(self) -> str:
        return self.translate(
            de="Hier können Sie den Bericht ansehen", en="Here you can view the report"
        )

    @rx.var
    def delete_report_title(self) -> str:
        return self.translate(de="Bericht löschen", en="Delete Report")

    @rx.var
    def delete_report_content(self) -> str:
        return self.translate(
            de="Möchten Sie diesen Bericht wirklich löschen?",
            en="Are you sure you want to delete this report?",
        )

    @rx.var
    def deleted_report_title(self) -> str:
        return self.translate(
            de="[Gelöscht]",
            en="[Deleted]",
        )

    # ReportViewPage Strings -------------------------------------------------------------------

    @rx.var
    def report_message(self) -> str:
        return self.translate(de="Gemeldete Nachricht:", en="Report Message:")

    @rx.var
    def report_detail(self) -> str:
        return self.translate(de="Details zur Meldung", en="Report Details")

    @rx.var
    def report_mark_as_read(self) -> str:
        return self.translate(de="Als gelesen markieren", en="Mark as Read")

    @rx.var
    def report_mark_as_unread(self) -> str:
        return self.translate(de="Als ungelesen markieren", en="Mark as Unread")

    @rx.var
    def report_submitted_conversation(self) -> str:
        return self.translate(de="Eingereichter Chat:", en="Submitted Conversation:")

    # Beta AI Strings ------------------------------------------------------------------

    @rx.var
    def level_ai_badge_label(self) -> str:
        """Label of the badge that marks Level AI exercises."""
        return self.translate(de="Level", en="Level")

    @rx.var
    def beta_ai_source_material_help(self) -> str:
        return self.translate(
            de="Lade zuerst eine PDF mit dem relevanten Lehrmaterial hoch, zum Beispiel Vorlesungsfolien oder ein Skript. Prüfe anschließend die Textvorschau: Dieses Material dient der KI als Grundlage für die Konzepte und Fragen.",
            en="First upload a PDF containing the relevant teaching material, such as lecture slides or notes. Then check the text preview: the AI uses this material as the basis for concepts and questions.",
        )

    @rx.var
    def beta_ai_exercise_metadata_help(self) -> str:
        return self.translate(
            de="Vergib einen aussagekräftigen Titel und beschreibe das Lernziel sowie den gewünschten Schwerpunkt. Wähle die Anzahl der Konzepte, Kernpunkte und Fehlvorstellungen pro Konzept und klicke auf „Konzepte generieren“. Die Vorschläge kannst du im nächsten Abschnitt bearbeiten. Mehr über Kernpunkte und den Ablauf erfährst du über das Info-Symbol neben „Übungsinformationen“.",
            en="Enter a meaningful title and describe the learning objective and focus. Choose the number of concepts, core points and misconceptions per concept, then click “Generate concepts”. You can edit the suggestions in the next section. For more information about core points and how Level AI works, click the info icon next to “Exercise metadata”.",
        )

    @rx.var
    def beta_ai_builder_info_title(self) -> str:
        return self.translate(de="So funktioniert Level AI", en="How Level AI works")

    @rx.var
    def beta_ai_builder_concept_info(self) -> str:
        return self.translate(
            de="**Konzept = eine zusammenhängende Lerneinheit**\n\nEin Konzept legt fest, welches Thema Studierende verstehen sollen. Zu jedem Konzept gehören Kernpunkte (erwartetes Wissen) und Fehlvorstellungen (typische Denkfehler). Studierende bearbeiten dasselbe Konzept auf drei Levels, bevor sie zum nächsten Konzept wechseln.",
            en="**Concept = one coherent learning unit**\n\nA concept defines the topic students should understand. Each concept has core points (expected knowledge) and misconceptions (common misunderstandings). Students work through the same concept at three levels before moving to the next concept.",
        )

    @rx.var
    def beta_ai_builder_core_points_info(self) -> str:
        return self.translate(
            de="**Kernpunkte = die Bausteine des erwarteten Wissens**\n\nFormuliere jeden Kernpunkt als eine konkrete, fachlich richtige Aussage zum Konzept. Im Basic Understanding müssen Studierende alle Kernpunkte in eigenen Worten abdecken. Die KI sammelt diese Nachweise über mehrere Antworten; nicht alle müssen in einer einzigen Antwort vorkommen. Kernpunkte sind Bewertungskriterien, keine vorgegebenen Fragen.",
            en="**Core points = the building blocks of expected knowledge**\n\nWrite each core point as a specific, correct statement about the concept. In Basic Understanding, students must cover all core points in their own words. The AI collects this evidence across answers; they do not all have to appear in a single answer. Core points are assessment criteria, not predefined questions.",
        )

    @rx.var
    def beta_ai_builder_misconceptions_info(self) -> str:
        return self.translate(
            de="**Fehlvorstellungen = typische Denkfehler zum Konzept**\n\nBeschreibe falsche Annahmen, die Studierende häufig haben. Sie helfen der KI, problematische Antworten zu erkennen und gezielt nachzufragen. Eine erkannte Fehlvorstellung muss geklärt werden, bevor es weitergeht. Fehlvorstellungen sind weder zusätzliche Kernpunkte noch ein eigenes Level.",
            en="**Misconceptions = common misunderstandings about the concept**\n\nDescribe incorrect assumptions students often make. These help the AI recognize problematic answers and ask targeted follow-up questions. A detected misconception must be resolved before progressing. Misconceptions are neither additional core points nor a separate level.",
        )

    @rx.var
    def beta_ai_builder_levels_title(self) -> str:
        return self.translate(
            de="Dasselbe Konzept auf drei Lernlevels",
            en="The same concept at three learning levels",
        )

    @rx.var
    def beta_ai_builder_basic_info(self) -> str:
        return self.translate(
            de="**1.  Basic Understanding: alle Kernpunkte abdecken**\n\nStudierende zeigen das grundlegende Wissen zum Konzept. Die KI fragt gezielt nach noch fehlenden Kernpunkten. Erst wenn alle Kernpunkte ausreichend abgedeckt und aktive Fehlvorstellungen geklärt sind, ist Basic Understanding abgeschlossen. Danach folgt Explain.",
            en="**1.  Basic Understanding: cover all core points**\n\nStudents demonstrate the concept’s foundational knowledge. The AI follows up on any missing core points. Basic Understanding is complete only when all core points are sufficiently covered and active misconceptions are resolved. Then the student moves to Explain.",
        )

    @rx.var
    def beta_ai_builder_explain_info(self) -> str:
        return self.translate(
            de="**2.  Explain: Zusammenhänge begründen**\n\nAufbauend auf den abgedeckten Kernpunkten erklären Studierende, warum oder wie das Konzept funktioniert und wie seine Bestandteile zusammenhängen. Es geht nicht darum, dieselben Fakten erneut aufzuzählen. Eine ausreichend begründete Antwort ohne aktive Fehlvorstellungen schließt dieses Level ab; danach folgt Compare & Apply.",
            en="**2.  Explain: explain the reasoning**\n\nBuilding on the covered core points, students explain why or how the concept works and how its parts relate. This is not another list of the same facts. A sufficiently reasoned answer without active misconceptions completes this level; Compare & Apply follows.",
        )

    @rx.var
    def beta_ai_builder_apply_info(self) -> str:
        return self.translate(
            de="**3.  Compare & Apply: Wissen übertragen**\n\nStudierende wenden das Konzept auf einen neuen Fall an oder vergleichen es mit einem verwandten Fall und begründen Gemeinsamkeiten oder Unterschiede. So zeigen sie, dass sie das Wissen auch außerhalb der ursprünglichen Erklärung nutzen können. Nach erfolgreicher Bearbeitung ohne aktive Fehlvorstellungen ist das Konzept abgeschlossen.",
            en="**3.  Compare & Apply: transfer the knowledge**\n\nStudents apply the concept to a new case or compare it with a related case, explaining similarities or differences. This demonstrates that they can use their knowledge beyond the original explanation. Successful completion without active misconceptions finishes the concept.",
        )

    @rx.var
    def beta_ai_builder_flow_info(self) -> str:
        return self.translate(
            de="Für Lehrende: Die Anzahl der Konzepte bestimmt die Zahl der Lerneinheiten; die Kernpunkte bestimmen den Wissensumfang je Konzept. Alle drei Levels beziehen sich auf dieselbe Lerneinheit, nicht auf drei verschiedene Gruppen von Kernpunkten. Die KI erstellt passende Fragen und Rückfragen dynamisch. Entscheidend ist das gezeigte Verständnis, nicht eine feste Fragenzahl.",
            en="For lecturers: the concept count determines the number of learning units; the core points define the knowledge scope of each concept. All three levels concern the same learning unit, not three separate groups of core points. The AI creates suitable questions and follow-ups dynamically. Progress depends on demonstrated understanding, not a fixed question count.",
        )

    @rx.var
    def beta_ai_review_concepts_help(self) -> str:
        return self.translate(
            de="Prüfe jedes Konzept auf fachliche Richtigkeit und passenden Umfang. Ein Konzept ist ein Lerninhalt; seine Kernpunkte sind die einzelnen Aussagen, die Studierende erklären können sollen. Formuliere diese klar und ergänze typische Fehlvorstellungen als Hinweise für die KI. Du kannst Konzepte und Kernpunkte hinzufügen, bearbeiten oder entfernen. Jedes Konzept benötigt einen Namen und mindestens einen ausgefüllten Kernpunkt.",
            en="Check each concept for accuracy and appropriate scope. A concept is a learning topic; its core points are the individual statements students should be able to explain. Write these clearly and add common misconceptions as guidance for the AI. You can add, edit or remove concepts and core points. Each concept needs a name and at least one filled core point.",
        )

    @rx.var
    def beta_ai_exercise_settings_help(self) -> str:
        return self.translate(
            de="Lege fest, ob die Übung zunächst verborgen bleiben soll, und wähle bei Bedarf eine Abgabefrist und Tags. Speichere anschließend die Übung.",
            en="Decide whether the exercise should initially stay hidden, and optionally set a deadline and tags. Then save the exercise.",
        )

    @rx.var
    def beta_ai_estimated_duration(self) -> str:
        return self.translate(
            de="Geschätzte Bearbeitungszeit", en="Estimated completion time"
        )

    @rx.var
    def beta_ai_estimated_duration_prefix(self) -> str:
        return self.translate(
            de="Geschätzte Bearbeitungszeit: ca. ",
            en="Estimated completion time: about ",
        )

    @rx.var
    def beta_ai_estimated_duration_suffix(self) -> str:
        return self.translate(de=" Minuten", en=" minutes")

    @rx.var
    def classic_ai(self) -> str:
        """Student-facing name for the original exercise chat."""
        return self.translate(de="Classic AI", en="Classic AI")

    @rx.var
    def beta_ai(self) -> str:
        return self.translate(de="Level AI", en="Level AI")

    @rx.var
    def beta_ai_diagnosis_lab(self) -> str:
        return self.translate(
            de="Diagnoselabor von Level AI", en="Level AI Diagnosis Lab"
        )

    @rx.var
    def beta_ai_trace_logs(self) -> str:
        return self.translate(
            de="Ablaufprotokolle von Level AI", en="Level AI Trace Logs"
        )

    @rx.var
    def beta_ai_privacy_addendum(self) -> str:
        """Level AI privacy addendum for analysis."""
        return self.translate(
            de="**Ergänzung zur Datenschutzerklärung:** Konversationen aus Übungen in Level AI, auch nicht eingereichte, können in anonymisierter Form über den in der Datenschutzerklärung angegebenen Zeitraum hinaus gespeichert und für Tests bei der Entwicklung neuer Funktionen verwendet werden.",
            en="**Addendum to the Privacy Policy:** Conversations from Level AI exercises, including unsubmitted conversations, may be stored in anonymized form beyond the period specified in the Privacy Policy and used for testing during the development of new features.",
        )

    @rx.var
    def beta_ai_analysis_label(self) -> str:
        return self.translate(
            de="Analyse meiner Übungsdaten erlauben",
            en="Allow analysis of my exercise data",
        )

    @rx.var
    def beta_ai_analysis_details(self) -> str:
        return self.translate(de="Datenschutzhinweis", en="Privacy details")

    @rx.var
    def beta_ai_analysis_explanation(self) -> str:
        return self.translate(
            de="Diese Einstellung gilt für die gesamte Übung in Level AI, auch für nicht eingereichte Übungen. Wenn du den Haken entfernst, werden deine Übungsdaten nicht für zusätzliche Tests und Analysen verwendet. Chat und Abgabe funktionieren weiterhin. Du kannst die Einstellung jederzeit hier ändern. Vielen Dank für deine Unterstützung!",
            en="This setting applies to the entire Level AI exercise, including unsubmitted exercises. If you uncheck the box, your exercise data will not be used for additional testing and analysis. Chat and submission still work. You can change this setting here at any time. Thank you for your help!",
        )

    @rx.var
    def beta_ai_submitted_chat(self) -> str:
        return self.translate(
            de="Eingereichter Chat in Level AI", en="Submitted Level AI Chat"
        )

    @rx.var
    def beta_ai_view_submission(self) -> str:
        return self.translate(
            de="Deine Abgabe in Level AI ansehen", en="View your Level AI submission"
        )

    @rx.var
    def beta_ai_previous_concept(self) -> str:
        return self.translate(de="Vorheriges Konzept", en="Previous concept")

    @rx.var
    def beta_ai_next_concept(self) -> str:
        return self.translate(de="Nächstes Konzept", en="Next concept")

    @rx.var
    def beta_ai_source_file(self) -> str:
        return self.translate(de="Quelldatei: ", en="Source file: ")

    @rx.var
    def beta_ai_chat_diagnosis_info(self) -> str:
        return self.translate(
            de="Jede Nachricht wird einzeln ausgewertet. Für die weiteren Lernschritte werden anschließend alle bisher gesammelten Hinweise zum Konzept berücksichtigt.",
            en="This chat diagnoses each message as a latest turn, then uses cumulative concept evidence for policy decisions.",
        )

    @rx.var
    def beta_ai_no_messages(self) -> str:
        return self.translate(de="Noch keine Nachrichten.", en="No messages yet.")

    @rx.var
    def beta_ai_last_submit(self) -> str:
        return self.translate(de="Letzte Abgabe: ", en="Last submit: ")

    @rx.var
    def beta_ai_latest_diagnosis(self) -> str:
        return self.translate(
            de="Letzte Diagnose und Vorschau der Lernstrategie",
            en="Latest Diagnosis / Policy Preview",
        )

    @rx.var
    def beta_ai_no_diagnosis_chat(self) -> str:
        return self.translate(
            de="In diesem Chat wurde noch keine Diagnose durchgeführt.",
            en="No diagnosis has been run in this chat yet.",
        )

    @rx.var
    def beta_ai_started_exercise_content_locked(self) -> str:
        return self.translate(
            de="Diese Übung wurde bereits von mindestens einem Studierenden begonnen. Titel, Sichtbarkeit, Abgabefrist und Bearbeitungsdauer können weiterhin bearbeitet werden. Quellmaterial, Beschreibung, Konzepte, Kernpunkte und Fehlvorstellungen können deshalb nicht mehr verändert werden.",
            en="At least one student has already started this exercise. The title, visibility, deadline, and editing duration can still be changed. Its source material, description, concepts, core points, and misconceptions can no longer be changed.",
        )

    @rx.var
    def beta_ai_no_saved_exercises(self) -> str:
        return self.translate(
            de="Noch keine Übungen in Level AI gespeichert.",
            en="No Level AI exercises saved yet.",
        )

    @rx.var
    def beta_ai_delete_exercise_description(self) -> str:
        return self.translate(
            de="Diese Aktion kann nicht rückgängig gemacht werden. Beim Löschen dieser Übung in Level AI werden auch ihre Konzepte, Kernpunkte, Fehlvorstellungen, alle Chats und Ergebnisse der Studierenden, Ablaufprotokolle und Lernstände gelöscht.",
            en="This cannot be undone. Deleting this Level AI exercise also deletes its concepts, core points, misconceptions, all student chats/results, trace logs, and student concept states for this exercise.",
        )

    @rx.var
    def beta_ai_core_points(self) -> str:
        return self.translate(de="Kernpunkte", en="Core Points")

    @rx.var
    def beta_ai_misconceptions(self) -> str:
        return self.translate(de="Fehlvorstellungen", en="Misconceptions")

    @rx.var
    def beta_ai_no_core_points(self) -> str:
        return self.translate(
            de="Für dieses Konzept wurden keine Kernpunkte gespeichert.",
            en="No core points saved for this concept.",
        )

    @rx.var
    def beta_ai_no_misconceptions(self) -> str:
        return self.translate(
            de="Für dieses Konzept wurden keine Fehlvorstellungen gespeichert.",
            en="No misconceptions saved for this concept.",
        )

    @rx.var
    def beta_ai_source_material(self) -> str:
        return self.translate(de="1. Quellmaterial", en="1. Source material")

    @rx.var
    def beta_ai_select_pdf(self) -> str:
        return self.translate(de="PDF auswählen", en="Select PDF")

    @rx.var
    def beta_ai_drop_pdfs(self) -> str:
        return self.translate(
            de="Lege hier ein oder mehrere PDF-Dokumente der Vorlesung ab.",
            en="Drop one or more lecture PDFs here.",
        )

    @rx.var
    def beta_ai_preview(self) -> str:
        return self.translate(de="Vorschau", en="Preview")

    @rx.var
    def beta_ai_source_material_truncated(self) -> str:
        limit = gv.LEVEL_AI_MAX_SOURCE_MATERIAL_CHARS
        return self.translate(
            de=(
                "Das Material ist sehr lang. Für die Konzept-Generierung werden nur "
                f"die ersten {limit:,} Zeichen verwendet.".replace(",", ".")
            ),
            en=(
                "The material is very long. Only the first "
                f"{limit:,} characters are used to generate concepts."
            ),
        )

    @rx.var
    def beta_ai_exercise_metadata(self) -> str:
        return self.translate(de="2. Übungsinformationen", en="2. Exercise metadata")

    @rx.var
    def beta_ai_description_placeholder(self) -> str:
        return self.translate(
            de="(Optional) Hier kannst du die Übung beschreiben. Studierende sehen "
            "diesen Text als Beschreibung der Übung. Er wird außerdem an die KI "
            "übermittelt, wenn sie Konzepte und Kernpunkte erstellt.",
            en="(Optional) Describe the exercise here. Students can see this text "
            "as the exercise description. It is also sent to the AI when it "
            "generates concepts and core points.",
        )

    @rx.var
    def beta_ai_generation_targets(self) -> str:
        return self.translate(
            de="Zielwerte für die Generierung", en="Generation targets"
        )

    @rx.var
    def beta_ai_generation_targets_info(self) -> str:
        return self.translate(
            de="Richtwerte für die Anzahl der Inhalte, die mit der KI generiert werden.",
            en="Approximate counts used by the AI prompt.",
        )

    @rx.var
    def beta_ai_generate_concepts(self) -> str:
        return self.translate(de="Konzepte generieren", en="Generate Concepts")

    @rx.var
    def beta_ai_regenerate_concepts(self) -> str:
        return self.translate(
            de="Konzepte neu generieren (ersetzt die aktuelle Liste)",
            en="Regenerate Concepts (replaces current list)",
        )

    @rx.var
    def beta_ai_concepts(self) -> str:
        return self.translate(de="Konzepte", en="Concepts")

    @rx.var
    def beta_ai_review_concepts(self) -> str:
        return self.translate(de="3. Konzepte prüfen", en="3. Review concepts")

    @rx.var
    def beta_ai_exercise_settings(self) -> str:
        return self.translate(de="4. Übungseinstellungen", en="4. Exercise settings")

    @rx.var
    def beta_ai_add_concept(self) -> str:
        return self.translate(de="Konzept hinzufügen", en="Add Concept")

    @rx.var
    def beta_ai_add_core_point(self) -> str:
        return self.translate(de="Kernpunkt hinzufügen", en="Add Core Point")

    @rx.var
    def beta_ai_add_misconception(self) -> str:
        return self.translate(de="Fehlvorstellung hinzufügen", en="Add Misconception")

    @rx.var
    def beta_ai_no_concepts_yet(self) -> str:
        return self.translate(
            de="Noch keine Konzepte. Lade eine PDF hoch und generiere Konzepte.",
            en="No concepts yet. Upload a PDF and generate concepts.",
        )

    @rx.var
    def beta_ai_save_exercise(self) -> str:
        return self.translate(de="Übung speichern", en="Save Exercise")

    @rx.var
    def beta_ai_inspect(self) -> str:
        return self.translate(de="Ansehen", en="Inspect")

    @rx.var
    def beta_ai_action(self) -> str:
        return self.translate(de="Aktion", en="Action")

    @rx.var
    def beta_ai_actions(self) -> str:
        return self.translate(de="Aktionen", en="Actions")

    @rx.var
    def beta_ai_diagnosis_subtitle(self) -> str:
        return self.translate(
            de="Prüfe gespeicherte Konzeptdaten und führe für die Kernpunkte des ausgewählten Konzepts eine strukturierte Diagnose mit dem LLM durch.",
            en="Inspect saved concept data and run structured LLM diagnosis against the selected concept's core points.",
        )

    @rx.var
    def beta_ai_select_exercise_step(self) -> str:
        return self.translate(
            de="1. Übung in Level AI auswählen", en="1. Select Level AI Exercise"
        )

    @rx.var
    def beta_ai_select_concept_step(self) -> str:
        return self.translate(de="2. Konzept auswählen", en="2. Select Concept")

    @rx.var
    def beta_ai_inspect_concept_step(self) -> str:
        return self.translate(
            de="3. Konzeptdaten ansehen", en="3. Inspect Concept Data"
        )

    @rx.var
    def beta_ai_example_answer_step(self) -> str:
        return self.translate(
            de="4. Beispielantwort eines Studierenden", en="4. Example Student Answer"
        )

    @rx.var
    def beta_ai_diagnosis_output_step(self) -> str:
        return self.translate(de="5. Diagnoseergebnis", en="5. Diagnosis Output")

    @rx.var
    def beta_ai_select(self) -> str:
        return self.translate(de="Auswählen", en="Select")

    @rx.var
    def beta_ai_select_exercise_first(self) -> str:
        return self.translate(
            de="Wähle zuerst eine Übung aus.", en="Select an exercise first."
        )

    @rx.var
    def beta_ai_select_concept_first(self) -> str:
        return self.translate(
            de="Wähle zuerst ein Konzept aus.", en="Select a concept first."
        )

    @rx.var
    def beta_ai_selected_exercise(self) -> str:
        return self.translate(de="Ausgewählte Übung: ", en="Selected exercise: ")

    @rx.var
    def beta_ai_selected_concept(self) -> str:
        return self.translate(de="Ausgewähltes Konzept: ", en="Selected concept: ")

    @rx.var
    def beta_ai_no_concepts_in_exercise(self) -> str:
        return self.translate(
            de="Die ausgewählte Übung enthält keine Konzepte.",
            en="The selected exercise has no concepts.",
        )

    @rx.var
    def beta_ai_sample_answer_placeholder(self) -> str:
        return self.translate(
            de="Gib hier eine Beispielantwort ein …",
            en="Type a sample student answer here...",
        )

    @rx.var
    def beta_ai_diagnosis_actions_info(self) -> str:
        return self.translate(
            de="Nutze die schnelle Testdiagnose für Prüfungen der Benutzeroberfläche oder OpenAI für eine strukturierte Diagnose anhand der ausgewählten Kernpunkte.",
            en="Run the cheap mock diagnosis for UI checks or call OpenAI for a structured diagnosis against the selected core points.",
        )

    @rx.var
    def beta_ai_run_mock_diagnosis(self) -> str:
        return self.translate(de="Testdiagnose ausführen", en="Run Mock Diagnosis")

    @rx.var
    def beta_ai_run_llm_diagnosis(self) -> str:
        return self.translate(
            de="Diagnose mit dem LLM ausführen", en="Run LLM Diagnosis"
        )

    @rx.var
    def beta_ai_no_diagnosis(self) -> str:
        return self.translate(
            de="Noch keine Diagnose. Wähle ein Konzept, gib eine Antwort ein und führe eine Diagnose aus.",
            en="No diagnosis yet. Select a concept, enter an answer, and run a diagnosis.",
        )

    @rx.var
    def beta_ai_concept(self) -> str:
        return self.translate(de="Konzept", en="Concept")

    @rx.var
    def beta_ai_final_pattern(self) -> str:
        return self.translate(
            de="Von der Anwendung abschließend normalisiertes Muster",
            en="Final app-normalized pattern",
        )

    @rx.var
    def beta_ai_llm_suggested_pattern(self) -> str:
        return self.translate(
            de="Vom LLM vorgeschlagenes Muster: ", en="LLM suggested pattern: "
        )

    @rx.var
    def beta_ai_task_relevance(self) -> str:
        return self.translate(de="Aufgabenrelevanz: ", en="Task relevance: ")

    @rx.var
    def beta_ai_correctness(self) -> str:
        return self.translate(de="Korrektheit: ", en="Correctness: ")

    @rx.var
    def beta_ai_completeness(self) -> str:
        return self.translate(de="Vollständigkeit: ", en="Completeness: ")

    @rx.var
    def beta_ai_covered_core_point_ids(self) -> str:
        return self.translate(
            de="IDs der abgedeckten Kernpunkte", en="Covered Core Point IDs"
        )

    @rx.var
    def beta_ai_missing_core_point_ids(self) -> str:
        return self.translate(
            de="IDs der fehlenden Kernpunkte", en="Missing Core Point IDs"
        )

    @rx.var
    def beta_ai_evidence_snippets(self) -> str:
        return self.translate(de="Textbelege", en="Evidence Snippets")

    @rx.var
    def beta_ai_policy_preview(self) -> str:
        return self.translate(de="Vorschau der Lernstrategie", en="Policy Preview")

    @rx.var
    def beta_ai_rule(self) -> str:
        return self.translate(de="Regel: ", en="Rule: ")

    @rx.var
    def beta_ai_policy_action(self) -> str:
        return self.translate(de="Aktion: ", en="Action: ")

    @rx.var
    def beta_ai_focus_core_point(self) -> str:
        return self.translate(de="Kernpunkt im Fokus", en="Focus core point")

    @rx.var
    def beta_ai_feedback_brief(self) -> str:
        return self.translate(de="Kurzes Feedback", en="Feedback brief")

    @rx.var
    def beta_ai_rationale(self) -> str:
        return self.translate(de="Begründung", en="Rationale")

    @rx.var
    def beta_ai_suggested_tutor_prompt(self) -> str:
        return self.translate(
            de="Vorgeschlagener Prompt für den Tutor", en="Suggested tutor prompt"
        )

    @rx.var
    def beta_ai_audit_trace_preview(self) -> str:
        return self.translate(
            de="Vorschau des Prüfprotokolls", en="Audit Trace Preview"
        )

    @rx.var
    def beta_ai_audit_trace_info(self) -> str:
        return self.translate(
            de="Nachvollziehbare Vorschau der Diagnose, ihrer Validierung und der ausgewählten Strategieregel. Noch nicht gespeichert.",
            en="Replayable preview of the diagnosis, validation, and selected policy rule. Not persisted yet.",
        )

    @rx.var
    def beta_ai_trace_logs_subtitle(self) -> str:
        return self.translate(
            de="Prüfe gespeicherte Chats in Level AI sowie die Diagnose und Strategie der einzelnen Gesprächsschritte.",
            en="Inspect persisted Level AI chat conversations and per-turn diagnosis/policy traces.",
        )

    @rx.var
    def beta_ai_persisted_trace_logs(self) -> str:
        return self.translate(
            de="Gespeicherte Ablaufprotokolle", en="Persisted Trace Logs"
        )

    @rx.var
    def beta_ai_download_all(self) -> str:
        return self.translate(de="Alle herunterladen", en="Download all")

    @rx.var
    def beta_ai_no_trace_logs(self) -> str:
        return self.translate(
            de="Noch keine Ablaufprotokolle von Level AI vorhanden.",
            en="No Level AI trace logs found yet.",
        )

    @rx.var
    def beta_ai_trace_count(self) -> str:
        return self.translate(de="Anzahl der Protokolle", en="Trace count")

    @rx.var
    def beta_ai_updated_at(self) -> str:
        return self.translate(de="Aktualisiert am", en="Updated at")

    @rx.var
    def beta_ai_selected_trace_log(self) -> str:
        return self.translate(
            de="Ausgewähltes Ablaufprotokoll", en="Selected Trace Log"
        )

    @rx.var
    def beta_ai_policy_based_on(self) -> str:
        return self.translate(
            de="Grundlage der Lernstrategie: ", en="Policy based on: "
        )

    @rx.var
    def beta_ai_conversation_json(self) -> str:
        return self.translate(de="Konversation (JSON)", en="Conversation JSON")

    @rx.var
    def beta_ai_latest_turn_diagnosis_json(self) -> str:
        return self.translate(
            de="Diagnose des letzten Gesprächsschritts (JSON)",
            en="Latest Turn Diagnosis JSON",
        )

    @rx.var
    def beta_ai_cumulative_diagnosis_json(self) -> str:
        return self.translate(
            de="Für die Strategie verwendete Gesamtdiagnose (JSON)",
            en="Cumulative Diagnosis Used For Policy JSON",
        )

    @rx.var
    def beta_ai_latest_trace_json(self) -> str:
        return self.translate(
            de="Letztes Ablaufprotokoll (JSON)", en="Latest Trace JSON"
        )

    @rx.var
    def beta_ai_full_trace_history_json(self) -> str:
        return self.translate(
            de="Vollständiger Protokollverlauf (JSON)", en="Full Trace History JSON"
        )

    # Lecture Strings -----------------------------------------------------------------------------

    @rx.var
    def lecture_name(self) -> str:
        """Lecture name string."""
        return self.translate(de="Vorlesungsname", en="Lecture Name")

    @rx.var
    def lecture_lecturer(self) -> str:
        """Lecture lecturer string."""
        return self.translate(de="Dozent/-in", en="Lecturer")

    @rx.var
    def edit_lecture(self) -> str:
        """The string for the 'Edit Lecture' tab."""
        return self.translate(de="Vorlesung bearbeiten", en="Edit Lecture")

    @rx.var
    def copy_join_link(self) -> str:
        """Copy lecture join link button string."""
        return self.translate(de="Link kopieren", en="Copy join link")

    @rx.var
    def join_link_copied(self) -> str:
        """Lecture join link copied toast string."""
        return self.translate(
            de="Beitrittslink wurde in die Zwischenablage kopiert.",
            en="Join link copied to clipboard.",
        )

    @rx.var
    def delete_lecture(self) -> str:
        """Delete lecture button/title string."""
        return self.translate(de="Vorlesung löschen", en="Delete lecture")

    @rx.var
    def delete_lecture_description(self) -> str:
        """Delete lecture confirmation description."""
        return self.translate(
            de=(
                "Diese Aktion kann nicht rückgängig gemacht werden. Die Vorlesung "
                "und alle Mitgliedschaften in dieser Vorlesung werden gelöscht. "
                "Bitte geben Sie Ihr Passwort ein, um die Löschung zu bestätigen."
            ),
            en=(
                "This action cannot be undone. The lecture and all memberships in "
                "this lecture will be deleted. Please enter your password to confirm "
                "the deletion."
            ),
        )

    @rx.var
    def password_to_confirm_deletion(self) -> str:
        """Password prompt for destructive confirmations."""
        return self.translate(
            de="Passwort zur Bestätigung",
            en="Password to confirm",
        )

    # My Lectures Strings -------------------------------------------------------------------------

    @rx.var
    def my_lectures(self) -> str:
        """The string for the 'My Lectures' tab/page."""
        return self.translate(de="Meine Vorlesungen", en="My Lectures")

    @rx.var
    def joined_lectures(self) -> str:
        """Heading for lectures that the user is a member of."""
        return self.translate(de="Beigetretene Vorlesungen", en="Joined Lectures")

    @rx.var
    def other_lectures(self) -> str:
        """Heading for lectures that the user is not a member of (admin only)."""
        return self.translate(de="Andere Vorlesungen", en="Other Lectures")

    @rx.var
    def no_joined_lectures(self) -> str:
        """Message shown when the user has not joined any lectures yet."""
        return self.translate(
            de="Sie sind aktuell in keiner Vorlesung Mitglied.",
            en="You have not joined any lectures yet.",
        )

    @rx.var
    def no_matching_lectures(self) -> str:
        """Message shown when no lectures match the current filter."""
        return self.translate(
            de="Keine Vorlesungen entsprechen dem aktuellen Filter.",
            en="No lectures match the current filter.",
        )

    @rx.var
    def leave_lecture(self) -> str:
        """Leave lecture button/title string."""
        return self.translate(de="Vorlesung verlassen", en="Leave lecture")

    @rx.var
    def leave_lecture_description(self) -> str:
        """Leave lecture confirmation description."""
        return self.translate(
            de="Sie verlassen diese Vorlesung und verlieren den Zugriff darauf.",
            en="You will leave this lecture and lose access to it.",
        )

    @rx.var
    def add_member(self) -> str:
        """Add member button/title string."""
        return self.translate(de="Mitglied hinzufügen", en="Add member")

    @rx.var
    def members(self) -> str:
        """Members page heading."""
        return self.translate(de="Mitglieder", en="Members")

    @rx.var
    def add_member_description(self) -> str:
        """Add member dialog description."""
        return self.translate(
            de="Suchen Sie nach einem Benutzer und fügen Sie ihn dieser Vorlesung hinzu.",
            en="Search for a user and add them to this lecture.",
        )

    @rx.var
    def no_available_users(self) -> str:
        """Message shown when no users can be added to a lecture."""
        return self.translate(
            de="Keine Benutzer zum Hinzufügen gefunden.",
            en="No users available to add.",
        )

    @rx.var
    def no_members_found(self) -> str:
        """Message shown when a lecture has no members."""
        return self.translate(
            de="Keine Mitglieder gefunden.",
            en="No members found.",
        )

    @rx.var
    def all(self) -> str:
        """Label for all items."""
        return self.translate(de="Alle", en="All")

    @rx.var
    def not_joined(self) -> str:
        """Label for lectures without membership."""
        return self.translate(de="Nicht beigetreten", en="Not joined")

    @rx.var
    def owner_role(self) -> str:
        """Localized owner role label."""
        return self.translate(de="Besitzer", en="Owner")

    @rx.var
    def tutor_role(self) -> str:
        """Localized tutor role label."""
        return self.translate(de="Tutor", en="Tutor")

    @rx.var
    def student_role(self) -> str:
        """Localized student role label."""
        return self.translate(de="Student", en="Student")

    @rx.var
    def lecture_roles_description(self) -> str:
        return self.translate(
            de=textwrap.dedent(
                """
                - STUDENT: Kann Übungen ansehen und bearbeiten.
                - TUTOR: Kann zusätzlich Abgaben der Übungen einsehen.
                - OWNER: Kann alles (Vorlesungseinstellungen ändern, Übungen anlegen, Mitglieder verwalten...).
            """
            ),
            en=textwrap.dedent(
                """
                - STUDENT: Can work on exercises.
                - TUTOR: Can also view exercise submissions.
                - OWNER: Can do everything (change lecture settings, create exercises, manage members...).
            """
            ),
        )

    # All Lectures Strings ------------------------------------------------------------------------

    @rx.var
    def all_lectures(self) -> str:
        """The string for the 'All Lectures' tab/page."""
        return self.translate(de="Alle Vorlesungen", en="All Lectures")

    @rx.var
    def join(self) -> str:
        """Join button label."""
        return self.translate(de="Beitreten", en="Join")

    @rx.var
    def join_lecture(self) -> str:
        """Join lecture dialog title."""
        return self.translate(de="Vorlesung beitreten", en="Join Lecture")

    @rx.var
    def no_lecturer_information(self) -> str:
        """Fallback when no lecturer information is available."""
        return self.translate(de="Keine Angabe", en="No information")

    @rx.var
    def already_joined(self) -> str:
        """Label for already joined lectures."""
        return self.translate(de="Bereits beigetreten", en="Already joined")

    @rx.var
    def enter_registration_code(self) -> str:
        """Prompt to enter a lecture registration code."""
        return self.translate(
            de="Bitte geben Sie den Registrierungscode für diese Vorlesung ein.",
            en="Please enter the registration code for this lecture.",
        )

    @rx.var
    def no_registration_code_required(self) -> str:
        """Message when no lecture registration code is required."""
        return self.translate(
            de="Für diese Vorlesung ist kein Registrierungscode erforderlich.",
            en="No registration code is required for this lecture.",
        )

    @rx.var
    def no_lecture_details(self) -> str:
        """Message when no lecture details are available."""
        return self.translate(
            de="Für diese Vorlesung sind keine zusätzlichen Informationen hinterlegt.",
            en="No additional information is available for this lecture.",
        )

    @rx.var
    def no_available_lectures(self) -> str:
        """Message shown when there are no lectures to display."""
        return self.translate(
            de="Keine Vorlesung vorhanden.",
            en="No lectures available.",
        )

    # Member Strings --------------------------------------------------------------------------------

    @rx.var
    def kick_member_description(self) -> str:
        """Kick member confirmation description."""
        return self.translate(
            de="Diese Person wird aus der Vorlesung entfernt.",
            en="This person will be removed from the lecture.",
        )

    @rx.var
    def label_new_role(self) -> str:
        return self.translate(
            de="Neue Rolle:",
            en="New role:",
        )

    @rx.var
    def current(self) -> str:
        return self.translate(
            de="aktuell",
            en="current",
        )

    # Lecture_overview Strings --------------------------------------------------------------------------------

    @rx.var
    def overview(self) -> str:
        """Overview label."""
        return self.translate(
            de="Übersicht",
            en="Overview",
        )


class BackendTranslations:
    """Translations for use in the backend (where LanguageState is not available)."""

    # Beta AI states -------------------------------------------------------------------
    @staticmethod
    def beta_ai_exercise_not_found(language: Language) -> str:
        return translate(
            language,
            de="Übung in Level AI nicht gefunden.",
            en="Level AI exercise not found.",
        )

    @staticmethod
    def beta_ai_started_while_editing(language: Language) -> str:
        return translate(
            language,
            de="Die Übung wurde inzwischen von einem Studierenden begonnen. Die fachlichen Änderungen wurden deshalb nicht gespeichert. Lade die Seite neu, um nur noch administrative Angaben zu bearbeiten.",
            en="A student started this exercise while it was being edited, so the didactic changes were not saved. Reload the page to edit administrative fields only.",
        )

    @staticmethod
    def beta_ai_pdf_extraction_failed(language: Language, error: object) -> str:
        return translate(
            language,
            de=f"Text konnte nicht aus dem PDF-Dokument extrahiert werden: {error}",
            en=f"Failed to extract PDF text: {error}",
        )

    @staticmethod
    def beta_ai_pdf_extracted(language: Language) -> str:
        return translate(
            language,
            de="Text aus dem PDF-Dokument extrahiert.",
            en="PDF text extracted.",
        )

    @staticmethod
    def beta_ai_generation_failed(language: Language, error: object) -> str:
        return translate(
            language,
            de=f"Konzeptgenerierung fehlgeschlagen: {error}",
            en=f"Concept generation failed: {error}",
        )

    @staticmethod
    def beta_ai_concepts_generated(language: Language) -> str:
        return translate(
            language,
            de="Konzepte generiert. Bitte prüfe sie vor dem Speichern.",
            en="Concepts generated. Please review them before saving.",
        )

    @staticmethod
    def beta_ai_new_concept(language: Language) -> str:
        return translate(language, de="Neues Konzept", en="New concept")

    @staticmethod
    def beta_ai_generate_concept_first(language: Language) -> str:
        return translate(
            language,
            de="Bitte generiere oder ergänze zuerst mindestens ein Konzept.",
            en="Please generate or add at least one concept first.",
        )

    @staticmethod
    def beta_ai_concept_label_required(language: Language, concept: int) -> str:
        return translate(
            language,
            de=f"Konzept {concept} benötigt eine Bezeichnung.",
            en=f"Concept {concept} needs a non-empty label.",
        )

    @staticmethod
    def beta_ai_core_point_required(language: Language, concept: int) -> str:
        return translate(
            language,
            de=f"Konzept {concept} benötigt mindestens einen ausgefüllten Kernpunkt.",
            en=f"Concept {concept} needs at least one non-empty core point.",
        )

    @staticmethod
    def beta_ai_misconception_label_required(
        language: Language, concept: int, misconception: int
    ) -> str:
        return translate(
            language,
            de=f"Fehlvorstellung {misconception} in Konzept {concept} benötigt eine Bezeichnung.",
            en=f"Concept {concept}, misconception {misconception} needs a non-empty label.",
        )

    @staticmethod
    def beta_ai_title_exists(language: Language) -> str:
        return translate(
            language,
            de="Eine Übung mit diesem Titel existiert bereits in Level AI. Bitte wähle einen anderen Titel.",
            en="A Level AI exercise with this title already exists. Please choose a different title.",
        )

    @staticmethod
    def beta_ai_save_failed(language: Language, error: object) -> str:
        return translate(
            language,
            de=f"Übung in Level AI konnte nicht gespeichert werden: {error}",
            en=f"Failed to save Level AI exercise: {error}",
        )

    @staticmethod
    def beta_ai_exercise_saved(language: Language) -> str:
        return translate(
            language, de="Übung in Level AI gespeichert.", en="Level AI exercise saved."
        )

    @staticmethod
    def beta_ai_select_concept_first(language: Language) -> str:
        return translate(
            language, de="Wähle zuerst ein Konzept aus.", en="Select a concept first."
        )

    @staticmethod
    def beta_ai_enter_answer_first(language: Language) -> str:
        return translate(
            language,
            de="Gib zuerst eine Antwort ein.",
            en="Enter a student answer first.",
        )

    @staticmethod
    def beta_ai_concept_not_found(language: Language) -> str:
        return translate(
            language,
            de="Konzept in Level AI nicht gefunden.",
            en="Level AI concept not found.",
        )

    @staticmethod
    def beta_ai_llm_diagnosis_failed(language: Language, error: object) -> str:
        return translate(
            language,
            de=f"Diagnose mit dem LLM fehlgeschlagen: {error}",
            en=f"LLM diagnosis failed: {error}",
        )

    @staticmethod
    def beta_ai_llm_diagnosis_completed(language: Language) -> str:
        return translate(
            language,
            de="Diagnose mit dem LLM abgeschlossen.",
            en="LLM diagnosis completed.",
        )

    @staticmethod
    def beta_ai_complete_before_submit(language: Language) -> str:
        return translate(
            language,
            de="Bearbeite zuerst alle Konzepte der Übung in Level AI, bevor du einreichst.",
            en="Complete all Level AI concepts before submitting.",
        )

    @staticmethod
    def beta_ai_submitted(language: Language) -> str:
        return translate(
            language,
            de="Übung in Level AI eingereicht.",
            en="Level AI exercise submitted.",
        )

    @staticmethod
    def beta_ai_no_concept_registry(language: Language) -> str:
        return translate(
            language,
            de="Diese Übung enthält noch keine Konzepte.",
            en="This exercise has no concept registry yet.",
        )

    @staticmethod
    def beta_ai_generic_processing_error(language: Language) -> str:
        return translate(
            language,
            de="Beim Verarbeiten deiner Antwort ist etwas schiefgelaufen. Bitte versuche es noch einmal.",
            en="Something went wrong while processing your answer. Please try again.",
        )

    @staticmethod
    def beta_ai_no_selected_exercise(language: Language) -> str:
        return translate(
            language,
            de="Keine Übung in Level AI ausgewählt",
            en="No Level AI exercise selected",
        )

    @staticmethod
    def beta_ai_concept_progress(language: Language, current: int, total: int) -> str:
        return translate(
            language, de=f"Konzept {current}/{total}", en=f"Concept {current}/{total}"
        )

    @staticmethod
    def beta_ai_concept_summary(
        language: Language,
        *,
        progress: str,
        label: str,
        core_points: int,
        misconceptions: int,
        completed: bool,
    ) -> str:
        suffix = (
            translate(
                language,
                de=" | alle Konzepte abgeschlossen",
                en=" | all concepts completed",
            )
            if completed
            else ""
        )
        return translate(
            language,
            de=f"{progress}: {label} ({core_points} Kernpunkte, {misconceptions} Fehlvorstellungen){suffix}",
            en=f"{progress}: {label} ({core_points} core points, {misconceptions} misconceptions){suffix}",
        )

    @staticmethod
    def beta_ai_no_concepts_found(language: Language) -> str:
        return translate(
            language,
            de="Für diese Übung wurde kein Konzeptverzeichnis gefunden.",
            en="No concept registry found for this exercise.",
        )

    @staticmethod
    def beta_ai_trace_entries(language: Language, count: int) -> str:
        return translate(
            language,
            de=f"Einträge im Ablaufprotokoll: {count}",
            en=f"Trace entries: {count}",
        )

    @staticmethod
    def beta_ai_trace_log_id(language: Language, trace_id: int) -> str:
        return translate(
            language,
            de=f"ID des Ablaufprotokolls: {trace_id}",
            en=f"Trace log id: {trace_id}",
        )

    @staticmethod
    def beta_ai_concept_state_summary(
        language: Language,
        *,
        state: str,
        attempts: int,
        successful: int,
        misconceptions: int,
    ) -> str:
        return translate(
            language,
            de=f"Konzeptstatus: {state} | Versuche: {attempts} | Erfolgreich: {successful} | Fehlvorstellungen: {misconceptions}",
            en=f"Concept state: {state} | Attempts: {attempts} | Successful: {successful} | Misconceptions: {misconceptions}",
        )

    @staticmethod
    def beta_ai_evidence_summary(language: Language, covered: str, missing: str) -> str:
        return translate(
            language,
            de=f"Bisher abgedeckt:\n{covered}\n\nNoch offen:\n{missing}",
            en=f"Covered so far:\n{covered}\n\nStill missing:\n{missing}",
        )

    @staticmethod
    def beta_ai_none_yet(language: Language) -> str:
        return translate(language, de="Noch keine.", en="None yet.")

    @staticmethod
    def beta_ai_none(language: Language) -> str:
        return translate(language, de="Keine.", en="None.")

    @staticmethod
    def beta_ai_level_summary(
        language: Language, basic: str, explain: str, apply: str
    ) -> str:
        return translate(
            language,
            de=f"Stufen | Grundlagen: {basic} | Erklären: {explain} | Anwenden/Vergleichen: {apply}",
            en=f"Levels | Basic: {basic} | Explain: {explain} | Apply/Compare: {apply}",
        )

    @staticmethod
    def beta_ai_initial_message(
        language: Language, progress: str, label: str, question: str
    ) -> str:
        return translate(
            language,
            de=f"Wir starten mit {progress}: {label}. Ich begleite dich Schritt für Schritt und achte darauf, welche Ideen du schon in eigenen Worten erklärt hast.\n\nFrage: {question}",
            en=f"We will start with {progress}: {label}. I will guide you step by step and keep track of which ideas you have already explained in your own words.\n\nQuestion: {question}",
        )

    @staticmethod
    def beta_ai_initial_question(language: Language, label: str) -> str:
        return translate(
            language,
            de=f"Lass uns mit {label} starten. Kannst du die Grundidee in eigenen Worten erklären und ein konkretes Detail nennen?",
            en=f"Let's start with {label}. Can you explain the basic idea in your own words and give one concrete detail?",
        )

    @staticmethod
    def beta_ai_fallback_explain_question(language: Language, label: str) -> str:
        return translate(
            language,
            de=f"Die Grundpunkte zu {label} sind abgedeckt. Kannst du begründen, warum eine dieser Ideen für das Konzept wichtig ist?",
            en=f"The basic points of {label} are covered. Can you explain why one of these ideas is important for the concept?",
        )

    @staticmethod
    def beta_ai_fallback_apply_question(language: Language, label: str) -> str:
        return translate(
            language,
            de=f"Wende {label} auf ein kleines Beispiel an oder vergleiche es mit einem verwandten Fall. Was verändert sich dabei?",
            en=f"Apply {label} to a small example or compare it with a related case. What changes?",
        )

    @staticmethod
    def beta_ai_question_prefix(language: Language) -> str:
        return translate(language, de="Frage: ", en="Question: ")

    @staticmethod
    def beta_ai_transition(
        language: Language,
        *,
        previous: str,
        progress: str,
        label: str,
        question: str,
        automatic: bool,
    ) -> str:
        intro = (
            translate(
                language,
                de=f"Das vorherige Konzept ist abgeschlossen: {previous}.",
                en=f"The previous concept is complete: {previous}.",
            )
            if automatic
            else translate(
                language,
                de=f"Du hast das Konzept gewechselt. Vorheriges Konzept: {previous}.",
                en=f"You changed concepts. Previous concept: {previous}.",
            )
        )
        return translate(
            language,
            de=f"{intro}\n\nWir machen weiter mit {progress}: {label}.\n\nFrage: {question}",
            en=f"{intro}\n\nWe will continue with {progress}: {label}.\n\nQuestion: {question}",
        )

    @staticmethod
    def beta_ai_all_concepts_completed(language: Language) -> str:
        return translate(
            language,
            de="Sehr gut, du hast alle Konzepte dieser Übung in Level AI auf den erforderlichen Ebenen bearbeitet. Du kannst deine Unterhaltung jetzt einreichen.",
            en="Great, you have completed all concepts in this Level AI exercise at the required levels. You can now submit your conversation.",
        )

    @staticmethod
    def beta_ai_processing_failed(language: Language, step: str, error: object) -> str:
        names = {
            "diagnosis": ("Diagnose", "Diagnosis"),
            "student_state": ("Aktualisierung des Lernstands", "Student-state update"),
            "policy": ("Auswahl der Lernstrategie", "Policy selection"),
            "completion": ("Abschluss des Konzepts", "Concept completion"),
            "question_level": ("Auswahl des Fragenniveaus", "Question-level selection"),
            "tutor_response": ("Speichern der Tutor-Antwort", "Saving tutor response"),
        }
        de_name, en_name = names[step]
        return translate(
            language,
            de=f"{de_name} fehlgeschlagen: {error}",
            en=f"{en_name} failed: {error}",
        )

    @staticmethod
    def beta_ai_trace_logs_not_found(language: Language) -> str:
        return translate(
            language,
            de="Keine Ablaufprotokolle von Level AI gefunden.",
            en="Level AI trace logs not found.",
        )

    @staticmethod
    def beta_ai_result_not_found(language: Language) -> str:
        return translate(
            language,
            de="Verknüpfte Abgabe in Level AI nicht gefunden.",
            en="Linked Level AI exercise result not found.",
        )

    @staticmethod
    def beta_ai_trace_log_not_found(language: Language) -> str:
        return translate(
            language,
            de="Ablaufprotokoll von Level AI nicht gefunden.",
            en="Level AI trace log not found.",
        )

    @staticmethod
    def beta_ai_unknown_user(language: Language) -> str:
        return translate(language, de="Unbekannter Benutzer", en="Unknown user")

    @staticmethod
    def beta_ai_deleted_exercise(language: Language) -> str:
        return translate(language, de="<gelöschte Übung>", en="<deleted exercise>")

    @staticmethod
    def beta_ai_unnamed_file(language: Language) -> str:
        return translate(language, de="<unbenannte Datei>", en="<unnamed file>")

    # ManageUsersState -----------------------------------------------------------------
    @staticmethod
    def error_user_not_found(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Benutzer existiert nicht.",
            en="Error: User not found",
        )

    @staticmethod
    def deleted_user(language: Language, username: str) -> str:
        return translate(
            language,
            de=f"Benutzer '{username}' wurde gelöscht.",
            en=f"User '{username}' has been deleted.",
        )

    @staticmethod
    def error_password_too_long(language: Language) -> str:
        return translate(
            language,
            de=f"Fehler: Das Passwort darf maximal {gv.PASSWORD_MAX_BYTES} Bytes lang sein.",
            en=f"Error: The password cannot be longer than {gv.PASSWORD_MAX_BYTES} bytes.",
        )

    @staticmethod
    def error_email_invalid(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Die E-Mail-Adresse ist ungültig.",
            en="Error: The email address is not valid.",
        )

    @staticmethod
    def error_email_domain_not_allowed(language: Language, domains: str) -> str:
        return translate(
            language,
            de=f"Fehler: Nur E-Mail-Adressen dieser Domains sind erlaubt: {domains}",
            en=f"Error: Only email addresses of these domains are allowed: {domains}",
        )

    @staticmethod
    def error_user_info_missing(language: Language) -> str:
        return translate(
            language,
            de=(
                "Fehler: Die Daten dieses Kontos sind unvollständig (kein UserInfo"
                " Eintrag).  Details stehen im Server-Log."
            ),
            en=(
                "Error: The data of this account is incomplete (no UserInfo entry)."
                "  See the server log for details."
            ),
        )

    @staticmethod
    def admin_verification_email_sent(language: Language, email: str) -> str:
        return translate(
            language,
            de=f"Ein Bestätigungslink wurde an {email} gesendet.",
            en=f"A confirmation link has been sent to {email}.",
        )

    @staticmethod
    def admin_email_change_pending(language: Language, email: str) -> str:
        return translate(
            language,
            de=(
                f"Ein Bestätigungslink wurde an {email} gesendet.  Die E-Mail-Adresse"
                " wird erst geändert, wenn der Link geöffnet wurde."
            ),
            en=(
                f"A confirmation link has been sent to {email}.  The email address"
                " will only be changed once the link has been opened."
            ),
        )

    @staticmethod
    def admin_verification_email_failed(language: Language, email: str) -> str:
        return translate(
            language,
            de=(
                f"Fehler: Die Bestätigungs-E-Mail an {email} konnte nicht gesendet"
                " werden.  Alle anderen Änderungen wurden gespeichert.  Sie können die"
                " E-Mail später über 'Bestätigungs-E-Mail erneut senden' erneut"
                " verschicken."
            ),
            en=(
                f"Error: The confirmation email to {email} could not be sent.  All"
                " other changes have been saved.  You can try again later using"
                " 'Resend confirmation email'."
            ),
        )

    @staticmethod
    def admin_email_change_cancelled(language: Language) -> str:
        return translate(
            language,
            de=(
                "Die ausstehende Änderung der E-Mail-Adresse wurde verworfen, der"
                " bereits versendete Bestätigungslink ist ungültig."
            ),
            en=(
                "The pending change of the email address has been discarded, the"
                " confirmation link that was already sent is no longer valid."
            ),
        )

    @staticmethod
    def admin_nothing_to_verify(language: Language) -> str:
        return translate(
            language,
            de=(
                "Die E-Mail-Adresse dieses Benutzers ist bereits bestätigt und es ist"
                " keine Änderung ausstehend."
            ),
            en=(
                "The email address of this user is already confirmed and there is no"
                " pending change."
            ),
        )

    # Lecture states -------------------------------------------------------------------

    @staticmethod
    def lecture_name_already_exists(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Dieser Vorlesungsname existiert bereits.",
            en="Error: This lecture name already exists.",
        )

    @staticmethod
    def enter_lecture_name(language: Language) -> str:
        return translate(
            language,
            de="Bitte geben Sie einen Vorlesungsnamen ein.",
            en="Please enter a lecture name.",
        )

    @staticmethod
    def enter_lecturer_name(language: Language) -> str:
        return translate(
            language,
            de="Bitte geben Sie den Dozenten/die Dozentin ein.",
            en="Please enter the lecturer.",
        )

    @staticmethod
    def lecture_not_found(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Vorlesung nicht gefunden.",
            en="Error: Lecture not found.",
        )

    @staticmethod
    def already_joined_lecture(language: Language) -> str:
        return translate(
            language,
            de="Sie sind dieser Vorlesung bereits beigetreten.",
            en="You have already joined this lecture.",
        )

    @staticmethod
    def invalid_lecture_registration_code(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Der Registrierungscode für diese Vorlesung ist falsch.",
            en="Error: The registration code for this lecture is incorrect.",
        )

    @staticmethod
    def joined_lecture_successfully(language: Language) -> str:
        return translate(
            language,
            de="Vorlesung erfolgreich beigetreten.",
            en="Joined lecture successfully.",
        )

    @staticmethod
    def left_lecture_successfully(language: Language) -> str:
        return translate(
            language,
            de="Vorlesung erfolgreich verlassen.",
            en="Left lecture successfully.",
        )

    @staticmethod
    def not_joined_lecture(language: Language) -> str:
        return translate(
            language,
            de="Sie sind dieser Vorlesung nicht beigetreten.",
            en="You have not joined this lecture.",
        )

    @staticmethod
    def member_added_successfully(language: Language) -> str:
        return translate(
            language,
            de="Mitglied erfolgreich hinzugefügt.",
            en="Member added successfully.",
        )

    @staticmethod
    def user_already_lecture_member(language: Language) -> str:
        return translate(
            language,
            de="Dieser Benutzer ist bereits Mitglied dieser Vorlesung.",
            en="This user is already a member of this lecture.",
        )

    @staticmethod
    def lecture_deleted_successfully(language: Language) -> str:
        return translate(
            language,
            de="Vorlesung erfolgreich gelöscht.",
            en="Lecture deleted successfully.",
        )

    @staticmethod
    def cannot_delete_sole_lecture_owner(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Der Benutzer kann nicht gelöscht werden, da er der einzige Besitzer mindestens einer Vorlesung ist. Bitte weisen Sie zuerst einen anderen Besitzer zu oder löschen Sie die Vorlesung.",
            en="Error: Cannot delete user because they are the sole owner of at least one lecture. Please assign another owner or delete the lecture first.",
        )

    @staticmethod
    def cannot_remove_sole_lecture_owner(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Diese Aktion ist nicht möglich, da jede Vorlesung mindestens einen Besitzer behalten muss.",
            en="Error: This action is not possible because every lecture must keep at least one owner.",
        )

    @staticmethod
    def edit_role_title(language: Language, username: str) -> str:
        return translate(
            language,
            de=f"Rolle von {username} bearbeiten",
            en=f"Edit Role of {username}",
        )

    @staticmethod
    def invalid_password(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Das eingegebene Passwort ist falsch.",
            en="Error: The entered password is incorrect.",
        )

    # Account email flows ---------------------------------------------------------------
    @staticmethod
    def signup_welcome_subject(language: Language) -> str:
        return translate(
            language,
            de="Willkommen bei AI Tutor - bitte bestätigen Sie Ihre E-Mail-Adresse",
            en="Welcome to AI Tutor - please confirm your email address",
        )

    @staticmethod
    def signup_welcome_body(
        language: Language, *, username: str, verification_url: str, validity_hours: int
    ) -> str:
        return translate(
            language,
            de=textwrap.dedent(
                f"""
                Hallo {username},

                Ihr AI Tutor Konto wurde erstellt.

                Benutzername: {username}

                Bitte bestätigen Sie Ihre E-Mail-Adresse, indem Sie den folgenden Link
                öffnen.  Erst danach können Sie sich anmelden:
                <{verification_url}>

                Der Link ist {validity_hours} Stunden gültig.  Ist er abgelaufen, können
                Sie sich auf der Anmeldeseite einen neuen zusenden lassen.

                Falls Sie dieses Konto nicht erstellt haben, ignorieren Sie diese E-Mail
                bitte.  Ohne Bestätigung der Adresse kann das Konto nicht genutzt werden.
                """
            ).lstrip(),
            en=textwrap.dedent(
                f"""
                Hello {username},

                Your AI Tutor account has been created.

                Username: {username}

                Please confirm your email address by opening the following link.  Only
                then you will be able to log in:
                <{verification_url}>

                The link is valid for {validity_hours} hours.  If it has expired, you can
                request a new one on the login page.

                If you did not create this account, please ignore this email.  Without
                confirmation of the address the account cannot be used.
                """
            ).lstrip(),
        )

    @staticmethod
    def email_verification_subject(language: Language) -> str:
        return translate(
            language,
            de="AI Tutor - bitte bestätigen Sie Ihre E-Mail-Adresse",
            en="AI Tutor - please confirm your email address",
        )

    @staticmethod
    def email_verification_body(
        language: Language, *, username: str, verification_url: str, validity_hours: int
    ) -> str:
        return translate(
            language,
            de=textwrap.dedent(
                f"""
                Hallo {username},

                bitte bestätigen Sie Ihre E-Mail-Adresse, indem Sie den folgenden Link
                öffnen.  Erst danach können Sie sich anmelden:
                <{verification_url}>

                Der Link ist {validity_hours} Stunden gültig.  Ist er abgelaufen, können
                Sie sich auf der Anmeldeseite einen neuen zusenden lassen.

                Falls Sie diese E-Mail nicht angefordert haben, ignorieren Sie sie bitte.
                """
            ).lstrip(),
            en=textwrap.dedent(
                f"""
                Hello {username},

                please confirm your email address by opening the following link.  Only
                then you will be able to log in:
                <{verification_url}>

                The link is valid for {validity_hours} hours.  If it has expired, you can
                request a new one on the login page.

                If you did not request this email, please ignore it.
                """
            ).lstrip(),
        )

    @staticmethod
    def verification_email_resent(language: Language) -> str:
        return translate(
            language,
            de=(
                "Wir haben Ihnen eine neue E-Mail mit einem Bestätigungslink gesendet."
                "  Bitte prüfen Sie gegebenenfalls auch Ihren Spam-Ordner."
            ),
            en=(
                "We have sent you a new email containing a confirmation link.  If you"
                " cannot find it, please also check your spam folder."
            ),
        )

    @staticmethod
    def verification_email_resend_failed(language: Language) -> str:
        return translate(
            language,
            de=(
                "Fehler: Die Bestätigungs-E-Mail konnte nicht gesendet werden.  Bitte"
                " versuchen Sie es später noch einmal."
            ),
            en=(
                "Error: The confirmation email could not be sent.  Please try again"
                " later."
            ),
        )

    @staticmethod
    def verification_email_resend_cooldown(language: Language, *, seconds: int) -> str:
        # The cooldown is a couple of minutes, so whole minutes (rounded up) are
        # precise enough and read better than a seconds countdown.
        minutes = max(1, math.ceil(seconds / 60))
        return translate(
            language,
            de=(
                "Es wurde bereits vor Kurzem eine E-Mail an Sie gesendet.  Bitte"
                f" warten Sie noch {minutes}"
                f" {'Minute' if minutes == 1 else 'Minuten'}, bevor Sie eine neue"
                " anfordern."
            ),
            en=(
                "An email has been sent to you recently.  Please wait another"
                f" {minutes} {'minute' if minutes == 1 else 'minutes'} before"
                " requesting a new one."
            ),
        )

    @staticmethod
    def email_verified_successfully(language: Language) -> str:
        return translate(
            language,
            de="Ihre E-Mail-Adresse wurde bestätigt.  Sie können sich jetzt anmelden.",
            en="Your email address has been confirmed.  You can log in now.",
        )

    @staticmethod
    def email_already_verified(language: Language) -> str:
        return translate(
            language,
            de="Ihre E-Mail-Adresse ist bereits bestätigt.  Bitte melden Sie sich an.",
            en="Your email address is already confirmed.  Please log in.",
        )

    # Login -----------------------------------------------------------------------------
    @staticmethod
    def login_failed(language: Language) -> str:
        return translate(
            language,
            de="Benutzername oder Passwort falsch.  Bitte versuchen Sie es erneut.",
            en="Incorrect username or password.  Please try again.",
        )

    @staticmethod
    def account_disabled(language: Language) -> str:
        return translate(
            language,
            de="Dieses Konto ist deaktiviert.",
            en="This account is disabled.",
        )

    @staticmethod
    def error_account_data_inconsistent(language: Language) -> str:
        return translate(
            language,
            de=(
                "Fehler: Die Daten dieses Kontos sind unvollständig, eine Anmeldung ist"
                " nicht möglich.  Bitte wenden Sie sich an das AI Tutor Team."
            ),
            en=(
                "Error: The data of this account is incomplete, logging in is not"
                " possible.  Please contact the AI Tutor team."
            ),
        )

    # LectureManageExercisesState ------------------------------------------------------
    @staticmethod
    def exercise_title_already_exists(language: Language, title: str) -> str:
        return translate(
            language,
            de=(
                f"Der Titel '{title}' wird bereits von einer anderen Übung verwendet. "
                "Bitte wählen Sie einen anderen Titel."
            ),
            en=(
                f"The title '{title}' is already used by another exercise. "
                "Please choose a different title."
            ),
        )

    @staticmethod
    def tagname_already_exists(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Dieser Tag Name existiert bereits.",
            en="Error: This tag name already exists.",
        )

    @staticmethod
    def tag_renamed_successfully(language: Language) -> str:
        return translate(
            language,
            de="Tag erfolgreich umbenannt.",
            en="Tag renamed successfully.",
        )

    @staticmethod
    def exercise_added(language: Language) -> str:
        return translate(
            language,
            de="Übung erfolgreich hinzugefügt",
            en="Exercise added successfully",
        )

    @staticmethod
    def tag_was_added(language: Language) -> str:
        return translate(
            language,
            de="Tag erfolgreich hinzugefügt.",
            en="Tag has been added successfully.",
        )

    @staticmethod
    def changes_saved(language: Language) -> str:
        return translate(
            language,
            de="Änderungen erfolgreich gespeichert.",
            en="Changes saved successfully.",
        )

    @staticmethod
    def tag_deleted(language: Language) -> str:
        return translate(
            language,
            de="Tag erfolgreich gelöscht",
            en="Tag deleted successfully",
        )

    @staticmethod
    def exercise_deleted(language: Language) -> str:
        return translate(
            language,
            de="Übung erfolgreich gelöscht",
            en="Exercise deleted successfully",
        )

    @staticmethod
    def selected_exercises_deleted(language: Language) -> str:
        return translate(
            language,
            de="Ausgewählte Übungen erfolgreich gelöscht",
            en="Selected exercises deleted successfully",
        )

    @staticmethod
    def successfully_imported_exercises(language: Language, count: int) -> str:
        return translate(
            language,
            de=f"{count} Übungen erfolgreich importiert.",
            en=f"{count} exercises imported successfully.",
        )

    @staticmethod
    def added_new_prompts(language: Language, prompt_list: str) -> str:
        return translate(
            language,
            de=f"Neue Prompts hinzugefügt: \n {prompt_list}",
            en=f"Added new prompts: \n {prompt_list}",
        )

    @staticmethod
    def added_and_renamed_conflicting_prompts(
        language: Language, prompt_list: str
    ) -> str:
        return translate(
            language,
            de=f"Konfliktierende Prompts hinzugefügt und umbenannt: \n {prompt_list}",
            en=f"Added and renamed conflicting prompts: \n {prompt_list}",
        )

    @staticmethod
    def lesson_context_pdf_truncated_warning_message(
        language: Language, max_length: int
    ) -> str:
        return translate(
            language,
            de=f"Der Aufgabenkontext wurde auf {max_length:,} Zeichen gekürzt.".replace(
                ",", "."
            ),
            en=f"The lesson context was truncated to {max_length:,} characters.",
        )

    @staticmethod
    def lesson_context_pdf_extraction_failed(language: Language) -> str:
        return translate(
            language,
            de="Der Text konnte nicht aus dem PDF gelesen werden.",
            en="Could not read text from the PDF.",
        )

    @staticmethod
    def exercise_does_not_exist_anymore(language: Language) -> str:
        return translate(
            language,
            de=(
                "Die ausgewählte Übung existiert nicht."
                " Möglicherweise wurde sie von einem anderen Nutzer gelöscht."
                " Bitte laden Sie die Seite neu."
            ),
            en=(
                "The selected exercise does not exist anymore."
                " Maybe it got deleted by another user. Please reload the page."
            ),
        )

    # FinishedViewState ----------------------------------------------------------------
    @staticmethod
    def submission_deleted_title(language: Language) -> str:
        return translate(language, de="Abgabe gelöscht", en="Submission Deleted")

    @staticmethod
    def submission_deleted_description(language: Language) -> str:
        return translate(
            language,
            de="Ihre Abgabe wurde erfolgreich gelöscht.",
            en="Your submission has been deleted successfully.",
        )

    # ChatState ------------------------------------------------------------------------
    @staticmethod
    def successful_submit_title(language: Language) -> str:
        return translate(language, de="Abgabe", en="Submit")

    @staticmethod
    def successful_submit_description(language: Language) -> str:
        return translate(
            language,
            de="Die Aufgabe wurde erfolgreich abgegeben.",
            en="The exercise was submitted successfully.",
        )

    @staticmethod
    def prompt_loading_error(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Der Prompt für diese Übung konnte nicht geladen werden.",
            en="Error: The prompt for this exercise could not be loaded.",
        )

    @staticmethod
    def successful_report_title(language: Language) -> str:
        return translate(language, de="Bericht gesendet", en="Report submitted")

    @staticmethod
    def successful_report_description(language: Language) -> str:
        return translate(
            language,
            de="Vielen Dank für Ihre Rückmeldung!",
            en="Thank you for your feedback!",
        )

    @staticmethod
    def no_report_message_title(language: Language) -> str:
        return translate(language, de="Bericht fehlgeschlagen", en="Report failed")

    @staticmethod
    def no_report_message_description(language: Language) -> str:
        return translate(
            language,
            de="Ein leerer Bericht kann nicht eingereicht werden.",
            en="Cannot submit empty report.",
        )

    # UserSettingsState ----------------------------------------------------------------

    @staticmethod
    def change_password_message_success(language: Language) -> str:
        return translate(
            language,
            de="Passwort geändert.",
            en="Password Changed.",
        )

    @staticmethod
    def change_password_message_current_does_not_match(language: Language) -> str:
        return translate(
            language,
            de="Aktuelles Passwort ist falsch.",
            en="Current password is wrong.",
        )

    @staticmethod
    def change_password_message_confirmed_does_not_match(language: Language) -> str:
        return translate(
            language,
            de="'Neues' und 'bestätigtes' Passwort stimmen nicht überein.",
            en="'New' and 'Confirmed' password do not match.",
        )

    # ConfigurationState ---------------------------------------------------------------

    @staticmethod
    def config_saved(language: Language) -> str:
        return translate(
            language,
            de="Konfiguration erfolgreich gespeichert.",
            en="Configuration saved successfully.",
        )

    @staticmethod
    def banner_message_empty(language: Language) -> str:
        return translate(
            language,
            de="Der Banner-Text darf nicht leer sein, wenn der Banner aktiviert ist.",
            en="Banner message cannot be empty when banner is enabled.",
        )

    @staticmethod
    def prompts_saved(language: Language) -> str:
        return translate(
            language,
            de="Prompts erfolgreich gespeichert.",
            en="Prompts saved successfully.",
        )

    @staticmethod
    def prompt_added(language: Language) -> str:
        return translate(
            language,
            de="Prompt erfolgreich hinzugefügt.",
            en="Prompt added successfully.",
        )

    @staticmethod
    def prompt_names_unique_error(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Prompt Namen müssen eindeutig sein.",
            en="Error: Prompt names must be unique.",
        )

    @staticmethod
    def prompt_names_nonempty_error(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Prompt Namen dürfen nicht leer sein.",
            en="Error: Prompt names must not be empty.",
        )

    @staticmethod
    def prompt_deleted(language: Language) -> str:
        return translate(
            language,
            de="Prompt erfolgreich gelöscht.",
            en="Prompt deleted successfully.",
        )

    @staticmethod
    def replacement_prompt_not_found(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Ersatzprompt nicht gefunden.",
            en="Error: Replacement prompt not found.",
        )

    @staticmethod
    def prompt_used_in_lectures_cannot_delete(language: Language) -> str:
        return translate(
            language,
            de=(
                "Fehler: Dieser Prompt wird noch in einer Vorlesung verwendet "
                "und kann nicht global gelöscht werden."
            ),
            en=(
                "Error: This prompt is still used in a lecture and cannot be "
                "deleted globally."
            ),
        )

    @staticmethod
    def invalid_replacement_prompt(language: Language) -> str:
        return translate(
            language,
            de="Fehler: Ungültiger Ersatzprompt.",
            en="Error: Invalid replacement prompt.",
        )

    @staticmethod
    def lecturer_registration_token_expiration_too_long(
        language: Language, days: int
    ) -> str:
        return translate(
            language,
            de=f"Das Ablaufdatum darf maximal {days} Tage in der Zukunft liegen.",
            en=f"The expiration date cannot be more than {days} days in the future.",
        )

    # LectureTokenAnalyzerState ---------------------------------------------------------
    @staticmethod
    def all_option(language: Language) -> str:
        return translate(language, de="Alle", en="All")
