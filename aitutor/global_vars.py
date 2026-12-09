"""all global variables"""

from datetime import timedelta

import reflex as rx

TIME_FORMAT = "%d.%m.%Y %H:%M:%S MEZ"
MOMENT_DEADLINE_FORMAT = "DD.MM.YYYY, HH:mm"
MOMENT_DATE_FORMAT = "DD.MM.YYYY"
MOMENT_DATETIME_FORMAT = "YYYY-MM-DD HH:mm"
TIME_ZONE = "Europe/Berlin"

# ---- Search related global variables ----
SEARCH_USER_KEY = "user"
SEARCH_EXERCISE_KEY = "exercise"
SEARCH_TAG_KEY = "tag"
SEARCH_EXERCISE_TITLE_KEY = "title"
SEARCH_EXERCISE_DESCRIPTION_KEY = "description"

DEFAULT_CHECK_CONVERSATION_PROMPT = """Check if the answers of the student answered the exercise correctly.
If the student did not answer correctly, respond with what the errors are but do not give the solution.
If the student answered correctly, you can write one sentence that the student answered correctly and the task is finished."""  # noqa: E501

# ---- Chat related global variables ----
CHAT_TOKEN_WARNING_THRESHOLD = 0.8  # Show warning at x% of limit

"""colors"""
GREEN_CHECK_COLOR = rx.color("green", 9)
LEVEL_AI_BADGE_COLOR_SCHEME = "purple"
CLASSIC_AI_BADGE_COLOR_SCHEME = "gray"

# ---- Level AI ----
# Only this many characters of the teaching material are sent to concept generation.
LEVEL_AI_MAX_SOURCE_MATERIAL_CHARS = 200_000


# --- max length for UI input fields ---

# Auth
USERNAME_MAX_LEN = 100
EMAIL_MAX_LEN = 254
PASSWORD_MAX_BYTES = 72
REGISTRATION_CODE_MAX_LEN = 150

# Search
SEARCH_TEXT_MAX_LEN = 150

# Chat
CHAT_MESSAGE_MAX_LEN = 15_000
REPORT_MAX_LEN = 2_000


# --- account verification ---

#: How long a verification token stays valid after it has been issued.
VERIFICATION_TOKEN_VALIDITY = timedelta(hours=48)

#: How long a user has to wait before another verification mail may be sent to them.
#: Enforced server-side against ``VerificationToken.last_sent_at``.
VERIFICATION_RESEND_COOLDOWN = timedelta(minutes=5)

#: Accounts whose email address is still not confirmed this long after their creation
#: are deleted by the account cleanup (see ``aitutor/account_cleanup.py``).
UNVERIFIED_ACCOUNT_RETENTION = timedelta(weeks=2)
