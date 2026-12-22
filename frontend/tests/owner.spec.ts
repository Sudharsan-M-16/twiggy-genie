import { test, expect, type Page } from "@playwright/test";
async function signup(page: Page) {
  await page.goto("/");
  await page.getByRole("button", { name: "Sign in" }).first().click();
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  const email = "owner-check-" + crypto.randomUUID() + "@example.org";
  const pwd = crypto.randomUUID();
  async function credentials() {
    await form.getByLabel("Email").fill(email);
    await form.getByLabel("Password").fill(pwd);
  }
  await credentials();
  await form.getByLabel("Address").fill("Practice lane");
  await form.getByLabel("Allergens").fill("peanuts");
  await form.getByLabel(/Default budget/).fill("875");
  await form.getByRole("button", { name: "Register" }).click();
  await expect(page.getByRole("button", { name: "My profile" })).toBeVisible();
  return { form, credentials };
}
if (process.env.OFFICIAL === "1") {
  test("owner account retains saved preferences after a fresh login", async ({
    page,
  }) => {
    const { form, credentials } = await signup(page);
    await page.getByRole("button", { name: "My profile" }).click();
    await form.getByText("Sign out").click();
    await page.getByRole("button", { name: "Sign in" }).first().click();
    await credentials();
    await form.getByRole("button", { name: "Sign in" }).click();
    await page.getByRole("button", { name: "My profile" }).click();
    await expect(form.getByLabel("Address")).toHaveValue("Practice lane");
    await expect(form.getByLabel("Allergens")).toHaveValue(/peanut/);
    await expect(form.getByLabel(/Default budget/)).toHaveValue("875");
  });
  test("discovery pages fit narrow screens and show labelled artwork", async ({
    page,
  }) => {
    await page.goto("/");
    await page.locator("article").first().waitFor();
    const kitchens = await page.locator("article .kitchen").allTextContents();
    expect(new Set(kitchens).size).toBeGreaterThanOrEqual(2);
    for (const width of [320, 390, 430, 1440]) {
      await page.setViewportSize({ width, height: 860 });
      const size = await page.evaluate(() => [
        document.documentElement.scrollWidth,
        document.documentElement.scrollHeight,
      ]);
      expect(size[0]).toBeLessThanOrEqual(width);
      expect(size[1]).toBeLessThan(2600);
    }
    const seen = new Set<string>(),
      images = new Set<string>();
    while (seen.size < 30) {
      const cards = await page.locator("article").evaluateAll((nodes) =>
        nodes.map((el) => ({
          name: el.querySelector(".dish")?.textContent,
          art: el.querySelector(".photo")?.getAttribute("aria-label"),
          bg: getComputedStyle(el.querySelector(".photo")!).backgroundImage,
        })),
      );
      for (const c of cards) {
        expect(c.art).toContain(c.name!);
        expect(c.bg).not.toBe("none");
        seen.add(c.name!);
        images.add(c.bg);
      }
      if (seen.size >= 30) break;
      await page.getByRole("button", { name: "Next dishes" }).click();
    }
    expect(images.size).toBeGreaterThanOrEqual(12);
  });
  test("two different cart lines need a focused quantity clarification", async ({
    page,
  }) => {
    await signup(page);
    await page.locator("article .kitchen").first().click();
    await expect(page.getByText("Your matches", { exact: true })).toBeVisible({
      timeout: 15000,
    });
    for (const i of [0, 1]) {
      await page.locator("article button[aria-label^='Add ']").nth(i).click();
      await page.getByRole("button", { name: "Not now" }).click();
      const close = page.getByLabel("Close cart");
      if (await close.isVisible()) await close.click();
    }
    const box = page.getByLabel("Message Genie");
    await expect(box).toBeEditable();
    await box.fill("make it two");
    await box.press("Enter");
    await expect(
      page.getByText("Which cart item do you mean?", { exact: true }),
    ).toBeVisible({ timeout: 15000 });
    await expect(page.getByTestId("preview")).toHaveCount(0);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
  });
}

if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  test("page two spoken ordinal selects the first visible recommendation", async ({
    page,
  }) => {
    await page.goto("/");
    const box = page.getByLabel("Message Genie");
    await expect(box).toBeEditable({ timeout: 15000 });
    await box.fill("Find vegetarian food");
    await box.press("Enter");
    await expect(page.getByText("Your matches", { exact: true })).toBeVisible({
      timeout: 30000,
    });
    const first = page.locator("article .dish").first();
    const initial = await first.innerText();
    await page.getByRole("button", { name: "Next dishes" }).click();
    const expected = await first.innerText();
    expect(expected).not.toEqual(initial);
    await box.fill("Add the first one.");
    await box.press("Enter");
    await expect(page.getByTestId("preview")).toContainText(
      "1 × " + expected + " ·",
      { timeout: 15000 },
    );
    await page.getByRole("button", { name: "Not now" }).click();
  });
}

if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  test("profile edit removes earlier substitutes and refreshes eligible menu", async ({
    page,
  }) => {
    test.setTimeout(90000);
    await signup(page);
    const box = page.getByLabel("Message Genie");
    await box.fill("Find truffle pasta for two");
    await box.press("Enter");
    await expect(
      page.getByRole("heading", { name: "Alternatives" }),
    ).toBeVisible({ timeout: 30000 });
    await page.getByRole("button", { name: "My profile" }).click();
    const form = page.getByRole("dialog");
    await form.locator("select[name=diet]").selectOption("jain");
    await form.getByRole("button", { name: "Save changes" }).click();
    await expect(form).not.toBeVisible({ timeout: 15000 });
    await expect(
      page.getByRole("heading", { name: "On the menu" }),
    ).toBeVisible();
    await expect(page.locator("article").first()).toBeVisible();
    await expect(page.locator("article:not(:has(.jain))")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Next dishes" })).toHaveCount(
      1,
    );
    await expect(
      page.locator('article button[aria-label^="Add "]').first(),
    ).toHaveText("Add");
  });
}
