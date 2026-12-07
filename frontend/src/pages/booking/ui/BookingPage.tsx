import { useMeetingTypes } from "@/entities/meeting-type";
import { useEffect, useState } from "react";
import { getProblemMessage, type TimeInterval } from "@/shared/api";
import { useAvailability, useBookingWindow } from "../api/booking.query";
import { bookingDates, formatMoscowTime } from "../lib/calendar";

const choiceClass =
  "rounded-lg border border-slate-300 px-3 py-2 text-sm hover:border-slate-600 aria-pressed:bg-slate-900 aria-pressed:text-white";

export function BookingPage() {
  const catalog = useMeetingTypes();
  const [typeId, setTypeId] = useState("");
  const [date, setDate] = useState("");
  const [slot, setSlot] = useState<TimeInterval>();
  const [notice, setNotice] = useState<"slot_taken" | "date_outside_booking_window">();
  const calendar = useBookingWindow(Boolean(typeId));
  const availability = useAvailability(date, typeId);

  const { refetch: refreshWindow } = calendar;
  useEffect(() => {
    if (notice === "date_outside_booking_window") void refreshWindow();
  }, [notice, refreshWindow]);

  if (date && availability.error?.problem?.code === "date_outside_booking_window") {
    setNotice("date_outside_booking_window");
    setDate("");
    setSlot(undefined);
  }

  if (
    slot &&
    availability.isSuccess &&
    !availability.data.some((item) => Date.parse(item.startAt) === Date.parse(slot.startAt))
  ) {
    setSlot(undefined);
    setNotice("slot_taken");
  }

  function selectType(id: string) {
    if (id === typeId) return;
    setNotice(undefined);
    setTypeId(id);
    setSlot(undefined);
  }

  function returnToCatalog() {
    selectType("");
    setDate("");
    void catalog.refetch();
  }

  function selectDate(day: string) {
    if (day === date) return;
    setNotice(undefined);
    setDate(day);
    setSlot(undefined);
  }

  return (
    <section className="space-y-6">
      <h1 className="text-4xl font-bold tracking-tight text-slate-950">Запись на звонок</h1>
      {catalog.isPending && <p role="status">Загружаем типы встреч…</p>}
      {catalog.data?.length === 0 && <p>Пока нет типов встреч для записи.</p>}
      {catalog.error && catalog.error.kind !== "cancelled" && (
        <p role="alert">{getProblemMessage(catalog.error)}</p>
      )}
      {catalog.data && catalog.data.length > 0 && (
        <ul aria-label="Типы встреч" className="grid max-w-3xl gap-4 sm:grid-cols-2">
          {catalog.data.map((type) => (
            <li key={type.id} className="rounded-xl border border-slate-200 p-5">
              <h2 className="text-xl font-semibold text-slate-900">
                <button
                  type="button"
                  aria-pressed={type.id === typeId}
                  className="text-left underline-offset-4 hover:underline aria-pressed:underline"
                  onClick={() => selectType(type.id)}
                >
                  {type.name}
                </button>
              </h2>
              <p className="mt-1 text-sm font-medium text-slate-600">{type.durationMinutes} мин</p>
              {type.description && <p className="mt-3 text-slate-700">{type.description}</p>}
            </li>
          ))}
        </ul>
      )}
      {typeId && (
        <>
          {calendar.isLoading && <p role="status">Загружаем даты…</p>}
          {calendar.error && calendar.error.kind !== "cancelled" && (
            <p role="alert">{getProblemMessage(calendar.error)}</p>
          )}
          {calendar.data && (
            <fieldset>
              <legend className="mb-3 text-xl font-semibold">Дата по Москве</legend>
              <div className="flex max-w-3xl flex-wrap gap-2">
                {bookingDates(calendar.data).map((day) => (
                  <button
                    type="button"
                    key={day.date}
                    aria-pressed={day.date === date}
                    className={choiceClass}
                    onClick={() => selectDate(day.date)}
                  >
                    {day.label}
                  </button>
                ))}
              </div>
            </fieldset>
          )}
          {notice && <p role="status">{getProblemMessage(notice)}</p>}
          {date && (
            <fieldset>
              <legend className="mb-3 text-xl font-semibold">Время по Москве</legend>
              {availability.data?.length === 0 && (
                <p>Свободных интервалов нет. Выберите другой день.</p>
              )}
              {availability.error && availability.error.kind !== "cancelled" && (
                <p role="alert">{getProblemMessage(availability.error)}</p>
              )}
              {availability.error?.problem?.code === "meeting_type_not_found" && (
                <button type="button" className={choiceClass} onClick={returnToCatalog}>
                  Вернуться в каталог
                </button>
              )}
              {availability.isLoading && <p role="status">Загружаем интервалы…</p>}
              <div className="flex max-w-3xl flex-wrap gap-2">
                {availability.data?.map((interval) => (
                  <button
                    type="button"
                    key={interval.startAt}
                    className={choiceClass}
                    aria-pressed={
                      slot !== undefined &&
                      Date.parse(slot.startAt) === Date.parse(interval.startAt)
                    }
                    onClick={() => {
                      setSlot(interval);
                      setNotice(undefined);
                    }}
                  >
                    {formatMoscowTime(interval.startAt)}–{formatMoscowTime(interval.endAt)}
                  </button>
                ))}
              </div>
            </fieldset>
          )}
        </>
      )}
    </section>
  );
}
