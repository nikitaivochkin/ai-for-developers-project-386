import { useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MeetingTypesPage } from "@/pages/meeting-types";
import { BrowserRouter, Link, Route, Routes } from "react-router";
import { BookingPage } from "@/pages/booking";
import { HomePage } from "@/pages/home";

const bookingPath = "/booking";

export function App() {
  const [client] = useState(() => new QueryClient());
  return (
    <QueryClientProvider client={client}>
      <BrowserRouter>
        <header className="border-b border-slate-200 bg-slate-50">
          <nav className="mx-auto flex min-h-16 max-w-6xl items-center justify-between gap-4 px-5 sm:px-8">
            <Link to="/" className="font-bold text-slate-900">
              Календарь звонков
            </Link>
            <Link to="/meeting-types" className="ml-auto py-3 text-sm font-medium hover:underline">
              Типы встреч
            </Link>
            <Link
              to={bookingPath}
              className="py-3 text-sm font-medium text-slate-700 hover:underline"
            >
              Записаться
            </Link>
          </nav>
        </header>
        <main className="mx-auto max-w-6xl px-5 py-12 sm:px-8 sm:py-16">
          <Routes>
            <Route path="/" element={<HomePage bookingPath={bookingPath} />} />
            <Route path="/meeting-types" element={<MeetingTypesPage />} />
            <Route path={bookingPath} element={<BookingPage />} />
          </Routes>
        </main>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
