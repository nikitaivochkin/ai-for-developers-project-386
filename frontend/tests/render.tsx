import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import type { ReactElement } from "react";

export function renderPage(page: ReactElement) {
  return render(<QueryClientProvider client={new QueryClient()}>{page}</QueryClientProvider>);
}
