import type { BookingWindow, TimeInterval } from "@/shared/api";

const moscowDate = new Intl.DateTimeFormat("sv-SE", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  timeZone: "Europe/Moscow",
});
const dateLabel = new Intl.DateTimeFormat("ru-RU", {
  day: "numeric",
  month: "long",
  timeZone: "UTC",
});
const clock = new Intl.DateTimeFormat("ru-RU", {
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/Moscow",
});

export function moscowCalendarDate(instant: string) {
  return moscowDate.format(new Date(instant));
}

export function bookingDates({ firstDate, lastDate }: BookingWindow) {
  const first = moscowCalendarDate(firstDate);
  const last = new Date(moscowCalendarDate(lastDate));
  const days = [];

  // Walk calendar dates in UTC once the Moscow day has been determined.
  for (const day = new Date(first); day <= last; day.setUTCDate(day.getUTCDate() + 1)) {
    days.push({ date: day.toISOString().slice(0, 10), label: dateLabel.format(day) });
  }
  return days;
}

export function formatMoscowTime(instant: string) {
  return clock.format(new Date(instant));
}

const fullDate = new Intl.DateTimeFormat("ru-RU", {
  day: "numeric",
  month: "long",
  year: "numeric",
  timeZone: "Europe/Moscow",
});

export function formatMeetingTime(interval: TimeInterval) {
  return `${fullDate.format(new Date(interval.startAt))}, ${formatMoscowTime(interval.startAt)}–${formatMoscowTime(interval.endAt)} по Москве`;
}
