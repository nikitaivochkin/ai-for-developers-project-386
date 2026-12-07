import { calendarApi, useApiQuery } from "@/shared/api";
import { availabilityKey, bookingWindowKey, meetingTypesKey } from "./booking.keys";

export function useMeetingTypes() {
  return useApiQuery({
    queryKey: meetingTypesKey(),
    request: (signal) => calendarApi.listMeetingTypes({ signal }),
  });
}

export function useBookingWindow(enabled: boolean) {
  return useApiQuery({
    queryKey: bookingWindowKey(),
    request: (signal) => calendarApi.getBookingWindow({ signal }),
    enabled,
  });
}

export function useAvailability(date: string, typeId: string) {
  return useApiQuery({
    queryKey: availabilityKey(date, typeId),
    request: (signal) => calendarApi.listFreeIntervals({ date, id: typeId }, { signal }),
    enabled: Boolean(date && typeId),
    staleTime: 0,
    refetchOnWindowFocus: true,
  });
}
