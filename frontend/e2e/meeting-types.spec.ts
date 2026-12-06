import { expect, test } from "@playwright/test";

test("owner corrects the draft and a guest sees the saved meeting type", async ({
  page,
  browser,
}) => {
  await page.goto("/");
  await page.getByRole("link", { name: "Типы встреч" }).click();
  const name = page.getByLabel("Название");
  const description = page.getByLabel("Описание");
  const duration = page.getByLabel("Длительность, мин");
  await name.fill("Знакомство");
  await duration.fill("541");
  await page.getByRole("button", { name: "Создать тип встречи" }).click();
  await expect(page.getByText("Введите текст.")).toBeVisible();
  await expect(page.getByText("Введите целое число от 1 до 540.")).toBeVisible();
  await expect(name).toHaveValue("Знакомство");
  await expect(duration).toHaveValue("541");

  await description.fill("Обсудим задачу");
  await duration.fill("30");
  await page.getByRole("button", { name: "Создать тип встречи" }).click();
  await expect(page.getByRole("listitem").filter({ hasText: "Знакомство" })).toContainText(
    "30 мин",
  );

  const guest = await browser.newPage();
  await guest.goto("http://127.0.0.1:15173/booking");
  const item = guest.getByRole("listitem").filter({ hasText: "Знакомство" });
  await expect(item).toContainText("Обсудим задачу");
  await expect(item).toContainText("30 мин");
  await guest.close();
});

for (const failure of ["unknown problem", "network failure"]) {
  test(`preserves the draft on ${failure}`, async ({ page }) => {
    await page.goto("/meeting-types");
    await page.route("**/api/meeting-types", (route) => {
      if (route.request().method() !== "POST") return route.continue();
      if (failure === "network failure") return route.abort();
      return route.fulfill({
        status: 422,
        contentType: "application/problem+json",
        body: JSON.stringify({
          code: "future_code",
          title: "New failure",
          status: 422,
          type: "/problems/future_code",
        }),
      });
    });
    await page.getByLabel("Название").fill("Консультация");
    await page.getByLabel("Описание").fill("Обсудим проект");
    await page.getByLabel("Длительность, мин").fill("20");
    await page.getByRole("button", { name: "Создать тип встречи" }).click();
    await expect(page.getByRole("alert")).toHaveText(
      "Не удалось создать тип встречи. Попробуйте ещё раз.",
    );
    await expect(page.getByLabel("Название")).toHaveValue("Консультация");
    await expect(page.getByLabel("Описание")).toHaveValue("Обсудим проект");
    await expect(page.getByLabel("Длительность, мин")).toHaveValue("20");
  });
}
