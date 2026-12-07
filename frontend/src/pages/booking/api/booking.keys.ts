export const bookingWindowKey = () => ["booking-window"] as const;
export const availabilityDateKey = (date: string) => ["availability", date] as const;
export const availabilityKey = (date: string, typeId: string) =>
  [...availabilityDateKey(date), typeId] as const;
export const upcomingMeetingsKey = () => ["meetings", "upcoming"] as const;
