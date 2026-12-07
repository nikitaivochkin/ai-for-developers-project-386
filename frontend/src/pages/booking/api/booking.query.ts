import { calendarApi, useApiQuery } from "@/shared/api";
import { meetingTypesKey } from "./booking.keys";

export function useMeetingTypes() {
  return useApiQuery({
    queryKey: meetingTypesKey(),
    request: (signal) => calendarApi.listMeetingTypes({ signal }),
  });
}
