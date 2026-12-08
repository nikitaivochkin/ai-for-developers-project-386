import { formatMoscowTime } from "@/entities/meeting";
import type { CalendarDay, TimeInterval } from "@/shared/api";

const moscowDate = new Intl.DateTimeFormat("sv-SE", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  timeZone: "Europe/Moscow",
});

export const dateLabel = new Intl.DateTimeFormat("ru-RU", {
  day: "numeric",
  month: "long",
  timeZone: "UTC",
});

export const selectedDateLabel = new Intl.DateTimeFormat("ru-RU", {
  day: "numeric",
  month: "long",
  weekday: "long",
  timeZone: "UTC",
});

const monthLabel = new Intl.DateTimeFormat("ru-RU", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

export function moscowCalendarDate(instant: string) {
  return moscowDate.format(new Date(instant));
}

// The booking window starts tomorrow. Anchor the first grid to today's Moscow month.
export function initialMonthGrid(windowStart: string) {
  const month = new Date(moscowCalendarDate(windowStart));
  month.setUTCDate(month.getUTCDate() - 1);
  month.setUTCDate(1);
  const monday = new Date(month);
  monday.setUTCDate(1 - ((monday.getUTCDay() + 6) % 7));
  const sunday = new Date(monday);
  sunday.setUTCDate(sunday.getUTCDate() + 41);
  return {
    label: monthLabel.format(month),
    firstDate: monday.toISOString().slice(0, 10),
    lastDate: sunday.toISOString().slice(0, 10),
  };
}

export function freeCount(day: CalendarDay) {
  return day.slots.filter((slot) => slot.available).length;
}

export function timeLabel(slot: TimeInterval) {
  return `${formatMoscowTime(slot.startAt)}–${formatMoscowTime(slot.endAt)}`;
}
