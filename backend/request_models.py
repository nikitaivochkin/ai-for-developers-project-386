"""Request-specific normalization on top of the generated TypeSpec models."""

from pydantic import ConfigDict, field_validator

from generated.models.confirm_meeting_input import (
    ConfirmMeetingInput,
)
from generated.models.meeting_type_input import (
    MeetingTypeInput as GeneratedMeetingTypeInput,
)

__all__ = ["ConfirmMeetingInput", "MeetingTypeInput"]


class MeetingTypeInput(GeneratedMeetingTypeInput):
    model_config = ConfigDict(validate_by_name=False, validate_by_alias=True)

    @field_validator("id")
    @classmethod
    def reject_final_newline(cls, value: str) -> str:
        # Python's regex $ also matches just before a final newline.
        if value.endswith("\n"):
            raise ValueError(
                "The identifier must contain only lowercase letters, digits and hyphens."
            )
        return value

    @field_validator("name", mode="before")
    @classmethod
    def trim_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("description")
    @classmethod
    def reject_null_description(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Omit the description or provide a string.")
        return value
