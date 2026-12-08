namespace Calendar;

@minLength(1)
@maxLength(64)
@pattern("^[a-z0-9]+(-[a-z0-9]+)*$")
scalar MeetingTypeId extends string;

/** После удаления пробелов по краям остаётся хотя бы один непробельный символ. */
@pattern("\\S")
scalar NonBlankText extends string;

@minValue(1)
@maxValue(540)
scalar DurationMinutes extends int32;

@format("email")
scalar EmailAddress extends string;

@format("uuid")
scalar IdempotencyKey extends string;

model MeetingTypeInput {
  id: MeetingTypeId;
  name: NonBlankText;

  /** Сервер обрезает пробелы по краям. Пустое значение опускается в ответе. */
  description?: string;

  durationMinutes: DurationMinutes;
}

/** Каноническое представление для ответа на создание и для каталога. */
model MeetingType {
  id: MeetingTypeId;
  name: NonBlankText;
  description?: NonBlankText;
  durationMinutes: DurationMinutes;
}

/** Включительные границы — полночь первой и последней дат в Europe/Moscow. */
model BookingWindow {
  firstDate: offsetDateTime;
  lastDate: offsetDateTime;
}

/** Полуоткрытый интервал. Окончание одного звонка может совпадать с началом другого. */
model TimeInterval {
  startAt: offsetDateTime;
  endAt: offsetDateTime;
}

model CalendarSlot {
  ...TimeInterval;
  available: boolean;
}

/** За пределами окна slots пуст. Внутри окна перечислены все старты в рабочие часы. */
model CalendarDay {
  date: plainDate;
  inBookingWindow: boolean;
  slots: CalendarSlot[];
}

model GuestContacts {
  guestName: NonBlankText;
  email: EmailAddress;
}

model ConfirmMeetingInput {
  meetingTypeId: MeetingTypeId;

  /** Один из стартов с шагом 15 минут. Окончание рассчитывает сервер. */
  startAt: offsetDateTime;

  ...GuestContacts;
}

/** Ответ гостю при создании и при повторном получении той же встречи. */
model Meeting {
  id: string;
  meetingTypeId: MeetingTypeId;
  meetingTypeName: NonBlankText;
  ...TimeInterval;
}

model UpcomingMeeting {
  ...Meeting;
  ...GuestContacts;
}
