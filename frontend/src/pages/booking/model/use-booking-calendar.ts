import { useState } from "react";
import { useAvailability, useBookingWindow } from "../api/booking.query";
import { bookingMonthGrids, emptyGridMessage } from "../lib/calendar";

export function useBookingCalendar(typeId: string, date: string | undefined) {
  const calendar = useBookingWindow(Boolean(typeId));
  const months = calendar.data && bookingMonthGrids(calendar.data);
  const [showNext, setShowNext] = useState(false);
  const isNext = showNext && Boolean(months?.next);
  const grid = isNext ? months?.next : months?.current;
  const otherGrid = isNext ? months?.current : months?.next;
  const availability = useAvailability(grid?.firstDate ?? "", grid?.lastDate ?? "", typeId);
  // Subscribe to the other grid's cache without requesting a second month.
  const other = useAvailability(
    otherGrid?.firstDate ?? "",
    otherGrid?.lastDate ?? "",
    typeId,
    "cached",
  );
  const otherDays = other.isSuccess ? other.data : undefined;
  const day =
    availability.data?.find((cell) => cell.date === date) ??
    otherDays?.find((cell) => cell.date === date);
  const emptyMessage =
    calendar.data && availability.data?.length
      ? emptyGridMessage(availability.data, otherDays, calendar.data)
      : undefined;

  return {
    calendar,
    grid,
    availability,
    day,
    emptyMessage,
    previousMonth: isNext ? () => setShowNext(false) : undefined,
    nextMonth: !isNext && months?.next ? () => setShowNext(true) : undefined,
    showSelectedMonth: () => {
      if (grid && date && (date < grid.firstDate || date > grid.lastDate)) setShowNext(!isNext);
    },
    resetMonth: () => setShowNext(false),
  };
}
