import meeting_types
from generated.apis.default_api_base import BaseDefaultApi
from generated.models.health200_response import Health200Response
from generated.models.meeting_type import MeetingType


class CalendarApi(BaseDefaultApi):
    def health(self) -> Health200Response:
        return Health200Response(status="ok")

    def list_meeting_types(self) -> list[MeetingType]:
        return meeting_types.list_meeting_types()
