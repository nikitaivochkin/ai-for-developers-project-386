import type { FieldErrorCode, NewMeetingType, ProblemCode } from "@/shared/api";

const generic = "Не удалось создать тип встречи. Попробуйте ещё раз.";
const messages = {
  validation_failed: "Проверьте поля формы.",
  bad_request: generic,
  not_found: generic,
  method_not_allowed: generic,
  http_error: generic,
  internal_error: generic,
} satisfies Record<ProblemCode, string>;

const fieldMessages = {
  required: "Заполните поле.",
  invalid_text: "Введите текст.",
  invalid_duration: "Введите целое число от 1 до 540.",
  invalid_value: "Проверьте значение.",
} satisfies Record<FieldErrorCode, string>;

type FieldName = keyof NewMeetingType;
type FormErrors = { message?: string; fields: Partial<Record<FieldName, string>> };

function isKey<T extends object>(key: unknown, object: T): key is keyof T {
  return typeof key === "string" && Object.hasOwn(object, key);
}

const fieldsByPointer = {
  "/name": "name",
  "/description": "description",
  "/durationMinutes": "durationMinutes",
} as const;

export function formErrors(error: unknown): FormErrors {
  if (!error || typeof error !== "object" || !("code" in error) || !isKey(error.code, messages)) {
    return { message: generic, fields: {} };
  }
  if (error.code !== "validation_failed") return { message: messages[error.code], fields: {} };
  if (!("errors" in error) || !Array.isArray(error.errors) || !error.errors.length) {
    return { message: generic, fields: {} };
  }

  const result: FormErrors = { fields: {}, message: messages.validation_failed };
  const issues: unknown[] = error.errors;
  for (const issue of issues) {
    if (
      issue &&
      typeof issue === "object" &&
      "in" in issue &&
      issue.in === "body" &&
      "pointer" in issue &&
      "code" in issue &&
      isKey(issue.pointer, fieldsByPointer) &&
      isKey(issue.code, fieldMessages)
    ) {
      result.fields[fieldsByPointer[issue.pointer]] = fieldMessages[issue.code];
    } else {
      result.message = generic;
    }
  }
  return result;
}
