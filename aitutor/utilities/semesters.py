"""Utility functions related to semesters."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlmodel import Session, col, select

from aitutor.global_vars import TIME_ZONE
from aitutor.models import Semester


def today_in_time_zone() -> date:
    """Return today's date in TIME_ZONE (not in the server's local time zone)."""
    return datetime.now(ZoneInfo(TIME_ZONE)).date()


def get_current_semester(
    session: Session, *, today: date | None = None
) -> Semester | None:
    """
    Return the semester that contains ``today``, or None if there is none.

    If semesters overlap, the one that started most recently is returned.

    Args:
        session: Database session.
        today: Reference date. Defaults to the current date in TIME_ZONE.
    """
    if today is None:
        today = today_in_time_zone()
    return session.exec(
        select(Semester)
        .where(Semester.start_date <= today, Semester.end_date >= today)
        .order_by(col(Semester.start_date).desc())
    ).first()
