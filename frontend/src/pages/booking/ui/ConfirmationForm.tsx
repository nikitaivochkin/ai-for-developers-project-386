import type { UseFormReturn } from "react-hook-form";
import { getProblemMessage, type ApiError, type TimeInterval } from "@/shared/api";
import { formatMeetingTime } from "@/entities/meeting";
import type { GuestContacts } from "../model/use-booking-confirmation";

type Props = {
  form: UseFormReturn<GuestContacts>;
  slot: TimeInterval | undefined;
  typeName: string;
  error: ApiError | null;
  retryable: boolean;
  onEdit: () => void;
  pending: boolean;
  onSubmit: (values: GuestContacts) => void;
};

export function ConfirmationForm({
  form,
  slot,
  typeName,
  pending,
  retryable,
  error,
  onEdit,
  onSubmit,
}: Props) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = form;
  return (
    <form
      aria-labelledby="confirm-heading"
      noValidate
      onChange={onEdit}
      onSubmit={handleSubmit(onSubmit)}
      className="max-w-md space-y-4 rounded-xl border border-slate-200 p-5"
    >
      <h2 id="confirm-heading" className="text-xl font-semibold">
        Подтверждение записи
      </h2>
      {slot && (
        <div>
          <p className="font-semibold">{typeName}</p>
          <p>{formatMeetingTime(slot)}</p>
        </div>
      )}
      {(["guestName", "email"] as const).map((field) => (
        <div key={field}>
          <label htmlFor={field} className="block font-medium">
            {field === "email" ? "Email" : "Имя"}
          </label>
          <input
            readOnly={pending}
            id={field}
            type={field === "email" ? "email" : "text"}
            autoComplete={field === "email" ? "email" : "name"}
            className="mt-1 w-full rounded-lg border border-slate-400 p-2"
            {...register(field)}
            aria-invalid={Boolean(errors[field])}
            aria-describedby={errors[field] ? field + "-error" : undefined}
          />
          {errors[field] && (
            <p id={field + "-error"} className="text-red-700">
              {errors[field].message}
            </p>
          )}
        </div>
      ))}
      {error && error.kind !== "cancelled" && <p role="alert">{getProblemMessage(error)}</p>}
      <button
        disabled={pending || !slot}
        type="submit"
        className="rounded-lg bg-slate-900 px-4 py-2 font-medium text-white disabled:opacity-60"
      >
        {retryable ? "Повторить" : "Подтвердить запись"}
      </button>
    </form>
  );
}
