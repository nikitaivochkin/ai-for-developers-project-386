import { upcomingMeetingsKey } from "@/entities/meeting";
import { useQueryClient } from "@tanstack/react-query";
import { calendarApi, useApiMutation, type DefaultApiConfirmMeetingRequest } from "@/shared/api";
import { moscowCalendarDate } from "../lib/calendar";
import { availabilityForDate } from "./booking.keys";

export function useConfirmMeeting() {
  const client = useQueryClient();
  const invalidateDay = (startAt: string) =>
    client.invalidateQueries(availabilityForDate(moscowCalendarDate(startAt)));

  return useApiMutation({
    request: (attempt: DefaultApiConfirmMeetingRequest) => calendarApi.confirmMeeting(attempt),
    onSuccess: (meeting) => {
      void invalidateDay(meeting.startAt);
      void client.invalidateQueries({ queryKey: upcomingMeetingsKey() });
    },
    onError: (error, attempt) => {
      if (error.problem?.code === "slot_taken")
        void invalidateDay(attempt.confirmMeetingInput.startAt);
    },
  });
}
