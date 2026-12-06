import type { FormEvent, ReactNode } from "react";
import { MeetingTypeList, useCreateMeetingType } from "@/entities/meeting-type";
import type { NewMeetingType } from "@/shared/api";
import { formErrors } from "./formErrors";

const inputClass = "mt-1 w-full rounded-lg border bg-white px-3 py-2";

function Field({
  id,
  label,
  error,
  children,
}: {
  id: keyof NewMeetingType;
  label: string;
  error?: string;
  children: ReactNode;
}) {
  return (
    <div>
      <label htmlFor={id} className="font-medium">
        {label}
      </label>
      {children}
      {error && (
        <p id={id + "-error"} className="mt-1 text-sm text-red-800">
          {error}
        </p>
      )}
    </div>
  );
}

export function MeetingTypesPage() {
  const create = useCreateMeetingType();
  const errors = create.isError ? formErrors(create.error) : { fields: {} };

  function inputProps(id: keyof NewMeetingType) {
    return {
      id,
      name: id,
      className: inputClass,
      required: true,
      "aria-invalid": Boolean(errors.fields[id]),
      "aria-describedby": errors.fields[id] ? id + "-error" : undefined,
    };
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    create.mutate(
      {
        name: String(data.get("name")),
        description: String(data.get("description")),
        durationMinutes: Number(data.get("durationMinutes")),
      },
      { onSuccess: () => form.reset() },
    );
  }

  return (
    <section>
      <h1 className="mb-8 text-4xl font-bold tracking-tight">Типы встреч</h1>
      <div className="grid items-start gap-8 md:grid-cols-2">
        <form className="rounded-2xl border bg-white/90 p-6" noValidate onSubmit={submit}>
          <h2 className="mb-5 text-xl font-semibold">Новый тип встречи</h2>
          <fieldset disabled={create.isPending} className="grid gap-4">
            <Field id="name" label="Название" error={errors.fields.name}>
              <input {...inputProps("name")} />
            </Field>
            <Field id="description" label="Описание" error={errors.fields.description}>
              <textarea {...inputProps("description")} rows={3} />
            </Field>
            <Field
              id="durationMinutes"
              label="Длительность, мин"
              error={errors.fields.durationMinutes}
            >
              <input {...inputProps("durationMinutes")} type="number" min={1} max={540} step={1} />
            </Field>
            {errors.message && <p role="alert">{errors.message}</p>}
            <button className="justify-self-start rounded-xl bg-orange-700 px-5 py-3 font-semibold text-white hover:bg-orange-800 disabled:opacity-60">
              {create.isPending ? "Сохраняем…" : "Создать тип встречи"}
            </button>
          </fieldset>
        </form>
        <div>
          <h2 className="mb-4 text-xl font-semibold">Доступные типы встреч</h2>
          <MeetingTypeList />
        </div>
      </div>
    </section>
  );
}
