import { useQuery } from "@tanstack/react-query";
import { meetingTypesQuery } from "../api/meetingTypes";

type Selection = { id?: number; onSelect: (id: number) => void };

export function MeetingTypeList({ selection }: { selection?: Selection }) {
  const query = useQuery(meetingTypesQuery);
  if (query.isPending) return <p role="status">Загружаем типы встреч…</p>;
  if (query.isError)
    return (
      <div role="alert">
        Не удалось загрузить типы встреч.{" "}
        <button type="button" className="underline" onClick={() => void query.refetch()}>
          Повторить
        </button>
      </div>
    );
  if (!query.data.length) return <p>Пока нет доступных типов встреч.</p>;

  return (
    <ul className="grid gap-3">
      {query.data.map((type) => (
        <li key={type.id} className="rounded-xl border border-slate-200 bg-white/90 p-5">
          <div className="flex items-baseline justify-between gap-3">
            {selection ? (
              <label className="flex items-baseline gap-3 font-semibold">
                <input
                  type="radio"
                  name="meetingType"
                  checked={selection.id === type.id}
                  onChange={() => selection.onSelect(type.id)}
                />
                {type.name}
              </label>
            ) : (
              <strong>{type.name}</strong>
            )}
            <span className="shrink-0 text-sm text-slate-600">{type.durationMinutes} мин</span>
          </div>
          <p className="mt-2 whitespace-pre-line break-words text-slate-700">{type.description}</p>
        </li>
      ))}
    </ul>
  );
}
