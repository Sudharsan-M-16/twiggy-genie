import { expect, test, type Page } from "./journey";

const cities = ["Chennai", "Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"];

async function signUp(page: Page) {
  await page.goto("/");
  await page
    .getByRole("button", { name: "Sign in", exact: true })
    .first()
    .click();
  const profile = page.getByRole("dialog");
  await profile.getByText("Create account").first().click();
  await profile.getByLabel("Email").fill("city" + Date.now() + "@example.org");
  await profile.getByLabel("Password").fill("fixture-only-" + Date.now());
  await profile.getByLabel("Address").fill("Demo street");
  await profile.getByLabel("Allergens").fill("peanuts");
  await profile.getByRole("button", { name: "Register" }).click();
  await expect(page.getByRole("button", { name: "My profile" })).toBeVisible();
  return profile;
}

test("a guest sees the city control and starts with a clean menu in each city", async ({
  page,
}) => {
  await page.goto("/");
  const city = page.getByLabel("Demo city");
  await expect(city).toBeEnabled();
  await expect(city.locator("option")).toHaveText(cities);
  await page.getByRole("button", { name: "Filters", exact: true }).click();
  const query = page.getByLabel("Search dishes");
  await query.fill("old menu");
  const options =
    process.env.OFFICIAL === "1" ? cities.slice(1) : cities.slice(1, 3);
  for (const next of options) {
    const result = page.waitForResponse(
      (r) => r.url().includes("/api/eval/token") && r.ok(),
    );
    await city.selectOption(next);
    const menu = (await (await result).json()).menu.items;
    expect(menu.length).toBeGreaterThan(0);
    expect(menu.every((item: { city: string }) => item.city === next)).toBe(
      true,
    );
    await expect(city).toHaveValue(next);
    await expect(city).toBeEnabled();
    await expect(query).toHaveValue("");
    await expect(page.locator(".location")).toContainText("Change city");
    expect((await city.boundingBox())!.height).toBeGreaterThanOrEqual(44);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
});

test("signed-in city opens the saved city field and changing it retains the account", async ({
  page,
}) => {
  const profile = await signUp(page);
  const change = page.getByRole("button", { name: "Change city, Chennai" });
  await expect(change).toBeVisible();
  await change.focus();
  await page.keyboard.press("Enter");
  const select = profile.getByRole("combobox", { name: "City", exact: true });
  await expect(select).toBeFocused();
  await expect(select.locator("option")).toHaveText(cities);
  await select.selectOption("Mumbai");
  await page.keyboard.press("Escape");
  await expect(change).toBeFocused();
  await change.click();
  await expect(select).toHaveValue("Chennai");
  await select.selectOption("Bengaluru");
  await profile.getByRole("button", { name: "Save changes" }).click();
  const saved = page.getByRole("button", { name: "Change city, Bengaluru" });
  await expect(saved).toBeVisible();
  await page.reload();
  await saved.click();
  await expect(select).toHaveValue("Bengaluru");
  await expect(profile.getByLabel("Address")).toHaveValue("Demo street");
  await expect(profile.getByLabel("Allergens")).toHaveValue(/peanut/);
});

test("declining a city switch retains the guest cart and its review", async ({
  page,
}) => {
  await page.goto("/");
  await page
    .locator("article")
    .first()
    .getByRole("button", { name: /^Add / })
    .click();
  const review = page.getByTestId("preview");
  await expect(review).toBeVisible();
  const close = page.getByLabel("Close cart");
  if (await close.isVisible()) await close.click();
  const city = page.getByLabel("Demo city");
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.url().includes("/api/eval/token")) requests.push(r.method());
  });
  page.once("dialog", (dialog) => dialog.dismiss());
  await city.selectOption("Mumbai");
  await expect(city).toHaveValue("Chennai");
  if (!(await review.isVisible()))
    await page.getByRole("button", { name: /Open cart/ }).click();
  await expect(review).toBeVisible();
  expect(requests).toEqual([]);
});

test("a saved city cannot silently strand items in a different city", async ({
  page,
}) => {
  const form = await signUp(page);
  await page
    .locator("article")
    .first()
    .getByRole("button", { name: /^Add / })
    .click();
  await expect(page.getByTestId("preview")).toBeVisible();
  const close = page.getByLabel("Close cart");
  if (await close.isVisible()) await close.click();
  const writes: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "PUT" && r.url().endsWith("/api/profile"))
      writes.push("PUT");
  });
  await page.getByRole("button", { name: "My profile" }).click();
  await form
    .getByRole("combobox", { name: "City", exact: true })
    .selectOption("Mumbai");
  await form.getByRole("button", { name: "Save changes" }).click();
  await expect(form.getByRole("alert")).toContainText("cart");
  expect(writes).toEqual([]);
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: /Open cart, 1/ }),
  ).toBeVisible();
});
