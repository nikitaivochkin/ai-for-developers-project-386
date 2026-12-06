import { useState } from "react";
import { MeetingTypeList } from "@/entities/meeting-type";

export function BookingPage() {
  const [selectedId, setSelectedId] = useState<number>();
  return (
    <section className="max-w-2xl">
      <h1 className="mb-6 text-4xl font-bold tracking-tight">Выберите тип встречи</h1>
      <MeetingTypeList selection={{ id: selectedId, onSelect: setSelectedId }} />
    </section>
  );
}
