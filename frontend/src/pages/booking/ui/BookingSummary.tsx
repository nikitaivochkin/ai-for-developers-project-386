import type { CalendarDay, TimeInterval } from "@/shared/api";
import { freeCount, selectedDateLabel, timeLabel } from "../lib/calendar";

type Props = {
  day?: CalendarDay;
  slot?: TimeInterval;
  duration: number;
};

export function BookingSummary({ day, slot, duration }: Props) {
  const summary = [
    ["Выбранная дата", day ? selectedDateLabel.format(new Date(day.date)) : "Дата не выбрана"],
    ["Выбранное время", slot ? timeLabel(slot) : "Время не выбрано"],
    ["Свободно", day ? freeCount(day) : "—"],
    ["Длительность", `${duration} мин`],
  ];
  return (
    <section
      className="min-w-0 space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
      aria-labelledby="summary-title"
    >
      <h2 id="summary-title" className="text-lg font-semibold text-slate-950">
        Информация
      </h2>
      <dl className="space-y-2">
        {summary.map(([label, value]) => (
          <div key={label} className="rounded-xl bg-slate-100 p-3 text-sm">
            <dt className="text-slate-600">{label}</dt>
            <dd className="mt-1 font-medium">{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
