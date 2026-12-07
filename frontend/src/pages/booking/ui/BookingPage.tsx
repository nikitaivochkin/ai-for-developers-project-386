import { getProblemMessage } from "@/shared/api";
import { useMeetingTypes } from "../api/booking.query";

export function BookingPage() {
  const catalog = useMeetingTypes();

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
              <h2 className="text-xl font-semibold text-slate-900">{type.name}</h2>
              <p className="mt-1 text-sm font-medium text-slate-600">{type.durationMinutes} мин</p>
              {type.description && <p className="mt-3 text-slate-700">{type.description}</p>}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
