import { test, expect } from "@playwright/test";
test("incognito browse, edit, decline, approve, track and cancel", async ({
  page,
}, info) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  const btn = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await expect(page.getByRole("heading", { name: /craving/i })).toBeVisible();
  await expect(btn("Add Pepper Idli")).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await page.screenshot({ path: info.outputPath("home.png") });
  await btn("Add Pepper Idli").click();
  await expect(btn("Yes, place order")).toBeVisible();
  await btn("Not now").click();
  await expect(btn("Yes, place order")).toHaveCount(0);
  await btn("Increase Pepper Idli").click();
  await expect(page.getByTestId("preview")).toContainText("₹300");
  await btn("Yes, place order").click();
  await expect(btn("Cancel order")).toBeVisible();
  await btn("Cancel order").click();
  await expect(page.getByTestId("tracking")).toContainText(/cancelled/i);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  expect(errors).toEqual([]);
});
test("signup, change profile, sign out and login", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Sign in" }).first().click();
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  const email = "demo" + Date.now() + "@example.org";
  const password = "testing-only-" + Date.now();
  const fill = async () => {
    await form.getByLabel("Email").fill(email);
    await form.getByLabel("Password").fill(password);
  };
  await fill();
  await form.getByLabel("Address").fill("Demo street");
  await form.getByRole("button", { name: "Register" }).click();
  await page.getByRole("button", { name: "My profile" }).click();
  await form.getByLabel("Allergens").fill("peanuts, milk");
  await form.getByRole("button", { name: "Save changes" }).click();
  await expect(
    page.getByRole("button", { name: "Add Groundnut Rice" }),
  ).toHaveCount(0);
  await page.getByRole("button", { name: "My profile" }).click();
  await form.getByText("Sign out").click();
  await page.getByRole("button", { name: "Sign in" }).first().click();
  await fill();
  await form.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("button", { name: "My profile" })).toBeVisible();
});
