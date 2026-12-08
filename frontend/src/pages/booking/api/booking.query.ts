import { calendarApi, useApiQuery } from "@/shared/api";
import { availabilityKey, bookingWindowKey } from "./booking.keys";

export function useBookingWindow(enabled: boolean) {
  return useApiQuery({
    queryKey: bookingWindowKey(),
    request: (signal) => calendarApi.getBookingWindow({ signal }),
    enabled,
  });
}

export function useAvailability(
  firstDate: string,
  lastDate: string,
  typeId: string,
  enabled = true,
) {
  return useApiQuery({
    queryKey: availabilityKey(firstDate, lastDate, typeId),
    request: (signal) =>
      calendarApi.listCalendarDays({ firstDate, lastDate, id: typeId }, { signal }),
    enabled: enabled && Boolean(firstDate && lastDate && typeId),
    staleTime: 0,
    refetchOnWindowFocus: true,
  });
}
