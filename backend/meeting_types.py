import sqlite3

from database import connect
from generated.models.meeting_type import MeetingType
from generated.models.meeting_type_input import MeetingTypeInput
from problems import ApiProblem


def list_meeting_types() -> list[MeetingType]:
    with connect() as connection:
        rows = connection.execute(
            """SELECT id, name, description, duration_minutes
               FROM meeting_types ORDER BY creation_order"""
        )
        return [MeetingType.model_validate(dict(row)) for row in rows]


def create_meeting_type(data: MeetingTypeInput) -> MeetingType:
    with connect() as connection:
        row = connection.execute(
            """INSERT INTO meeting_types (id, name, description, duration_minutes)
               VALUES (?, ?, ?, ?) ON CONFLICT(id) DO NOTHING
               RETURNING id, name, description, duration_minutes""",
            (
                data.id,
                data.name,
                (data.description or "").strip() or None,
                data.duration_minutes,
            ),
        ).fetchone()
        if row is None:
            raise ApiProblem("meeting_type_id_taken")
        return MeetingType.model_validate(dict(row))


def get_meeting_type(
    connection: sqlite3.Connection, type_id: str
) -> MeetingType | None:
    row = connection.execute(
        """SELECT id, name, description, duration_minutes FROM meeting_types WHERE id = ?""",
        (type_id,),
    ).fetchone()
    return MeetingType.model_validate(dict(row)) if row else None
