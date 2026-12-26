import { cartLine } from "./cart-line";
import { test, expect } from "@playwright/test";

test("decrease reaches one, then trash removes the item and invalidates preview", async ({
  page,
}) => {
  await page.goto("/");
  const { name: dish } = await cartLine(page);
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await button(`Add ${dish}`).click();
  await expect(page.getByTestId("preview")).toContainText(`1 × ${dish}`);
  await button(`Increase ${dish}`).click();
  await expect(page.getByTestId("preview")).toContainText(`2 × ${dish}`);
  await button(`Decrease ${dish}`).click();
  await expect(page.getByTestId("preview")).toContainText(`1 × ${dish}`);
  const response = page.waitForResponse(
    (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
  );
  await button(`Remove ${dish}`).click();
  const removed = await response;
  expect(removed.status()).toBe(200);
  expect(removed.request().postDataJSON()).toMatchObject({ action: "remove" });
  expect(removed.request().postDataJSON()).not.toHaveProperty("quantity");
  await expect(page.getByTestId("preview")).toHaveCount(0);
  await expect(button(`Increase ${dish}`)).toHaveCount(0);
  await expect(
    page.getByText("Your cart is empty.", { exact: true }),
  ).toBeVisible();
});
