import { test, expect } from "@playwright/test";

test("decrease reaches one, then trash removes the item and invalidates preview", async ({
  page,
}) => {
  await page.goto("/");
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await button("Add Pepper Idli").click();
  await expect(page.getByTestId("preview")).toContainText("1 × Pepper Idli");
  await button("Increase Pepper Idli").click();
  await expect(page.getByTestId("preview")).toContainText("2 × Pepper Idli");
  await button("Decrease Pepper Idli").click();
  await expect(page.getByTestId("preview")).toContainText("1 × Pepper Idli");
  const response = page.waitForResponse(
    (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
  );
  await button("Remove Pepper Idli").click();
  const removed = await response;
  expect(removed.status()).toBe(200);
  expect(removed.request().postDataJSON()).toMatchObject({ action: "remove" });
  expect(removed.request().postDataJSON()).not.toHaveProperty("quantity");
  await expect(page.getByTestId("preview")).toHaveCount(0);
  await expect(button("Increase Pepper Idli")).toHaveCount(0);
  await expect(
    page.getByText("Your cart is empty.", { exact: true }),
  ).toBeVisible();
});
