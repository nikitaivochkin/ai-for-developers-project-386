from datetime import date

from fastapi import Response

import meeting_types
from generated.apis.default_api_base import BaseDefaultApi
from generated.models.booking_window import BookingWindow
from generated.models.health200_response import Health200Response
from generated.models.meeting_type import MeetingType
from generated.models.meeting_type_input import MeetingTypeInput
from generated.models.time_interval import TimeInterval
from generated.models.upcoming_meeting import UpcomingMeeting
from schedule import availability, clock
from schedule.upcoming import list_upcoming_meetings


class CalendarApi(BaseDefaultApi):
    def list_upcoming_meetings(self) -> list[UpcomingMeeting]:
        return list_upcoming_meetings(clock.now())

    def get_booking_window(self) -> BookingWindow:
        return availability.booking_window(clock.now())

    def list_free_intervals(self, id: str, var_date: date) -> list[TimeInterval]:
        return availability.list_free_intervals(id, var_date)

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
