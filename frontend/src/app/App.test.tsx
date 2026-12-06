import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, it } from "vitest";
import { App } from "./App";

afterEach(cleanup);

it.each(["navigation", "main"] as const)("opens booking from the home page %s", async (region) => {
  window.history.replaceState(null, "", "/");
  const guest = userEvent.setup();
  render(<App />);

  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Календарь звонков");
  const entry = within(screen.getByRole(region)).getByRole("link", { name: "Записаться" });
  await guest.click(entry);

  expect(await screen.findByRole("heading", { name: "Запись на звонок", level: 1 })).toBeTruthy();
  expect(window.location.pathname).toBe("/booking");
});
