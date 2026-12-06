from database import connect
from generated.models import MeetingType, NewMeetingType


def create_meeting_type(body: NewMeetingType) -> MeetingType:
    with connect() as connection:
        row = connection.execute(
            """
            INSERT INTO meeting_types (name, description, duration_minutes)
            VALUES (?, ?, ?) RETURNING id
            """,
            (body.name, body.description, body.durationMinutes),
        ).fetchone()
    return MeetingType(id=row["id"], **body.model_dump())


def list_meeting_types() -> list[MeetingType]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT id, name, description, duration_minutes AS durationMinutes "
            "FROM meeting_types ORDER BY id"
        )
        return [MeetingType.model_validate(dict(row)) for row in rows]
