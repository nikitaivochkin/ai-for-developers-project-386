from database import connect
from generated.models.meeting_type import MeetingType


def list_meeting_types() -> list[MeetingType]:
    with connect() as connection:
        rows = connection.execute(
            """SELECT id, name, description, duration_minutes
               FROM meeting_types ORDER BY creation_order"""
        )
        return [MeetingType.model_validate(dict(row)) for row in rows]
