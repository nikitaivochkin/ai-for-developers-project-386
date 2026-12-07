from fastapi import Response

import meeting_types
from generated.apis.default_api_base import BaseDefaultApi
from generated.models.health200_response import Health200Response
from generated.models.meeting_type import MeetingType
from generated.models.meeting_type_input import MeetingTypeInput


class CalendarApi(BaseDefaultApi):
    def health(self) -> Health200Response:
        return Health200Response(status="ok")

    def list_meeting_types(self) -> list[MeetingType]:
        return meeting_types.list_meeting_types()

    def create_meeting_type(
        self, meeting_type_input: MeetingTypeInput, response: Response
    ) -> MeetingType:
        result = meeting_types.create_meeting_type(meeting_type_input)
        response.status_code = 201
        return result
