import { test, expect } from "@playwright/test";
import axe from "axe-core";

// Instrument the browser before navigation. Production CSP blocks inline script tags.
test.beforeEach(async ({ page }) => {
  await page.addInitScript({ content: axe.source });
});

test("product journey with keyboard, contrast and reflow checks", async ({
  page,
}) => {
  await page.goto("/");
  await page.locator("article").first().waitFor();
  async function audit(view: string) {
    const findings = await page.evaluate(async () =>
      (
        await window.axe.run(document, {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => [
        v.id,
        v.nodes.length,
        v.nodes[0].target,
        v.nodes[0].failureSummary,
      ]),
    );
    console.log(view, JSON.stringify(findings));
    expect.soft(findings).toEqual([]);
  }
  await audit("menu");
  for (const width of [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 850 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
  }
  const signIn = page.getByRole("button", { name: "Sign in" }).first();
  await signIn.focus();
  await page.keyboard.press("Enter");
  await audit("login");
  const dialog = page.locator("dialog");
  await dialog.getByRole("button", { name: "Show characters" }).click();
  await expect(dialog.locator("[name=password]")).toHaveAttribute(
    "type",
    "text",
  );
  await page.keyboard.press("Escape");
  await expect(signIn).toBeFocused();
});

if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  test("page two second dish, preview and return to keyboard", async ({
    page,
  }, info) => {
    await page.goto("/");
    const composer = page.getByLabel("Message Genie");
    await expect(composer).toBeEditable();
    await composer.fill("Find vegetarian food");
    await composer.press("Enter");
    await expect(page.getByText("Your matches", { exact: true })).toBeVisible({
      timeout: 25000,
    });
    await page.getByLabel("Next dishes").click();
    const name = await page.locator("article .dish").nth(1).innerText();
    await composer.fill("Add the second one");
    await composer.press("Enter");
    const preview = page.getByTestId("preview");
    await expect(preview).toContainText("1 × " + name + " ·", {
      timeout: 15000,
    });
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    const failures = await page.evaluate(async () =>
      (
        await window.axe.run(document, {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => [
        v.id,
        v.nodes[0].target,
        v.nodes[0].failureSummary,
      ]),
    );
    expect.soft(failures).toEqual([]);
    if (process.env.CAPTURE_DIR)
      await page.screenshot({
        path:
          process.env.CAPTURE_DIR + "/" + info.project.name + "-preview.jpg",
      });
    if (info.project.name === "mobile") {
      await expect(page.getByLabel("Close cart")).toBeFocused();
      await page.keyboard.press("Escape");
      await expect(composer).toBeFocused();
      await page.getByLabel(/Open cart/).click();
    }
    await page.getByRole("button", { name: "Not now" }).click();
    await expect(preview).toHaveCount(0);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
  });
}

test("fresh demo uses one authoritative menu snapshot and a compact hero", async ({
  page,
}) => {
  const api: string[] = [];
  page.on("request", (r) => {
    const url = new URL(r.url());
    if (url.pathname.startsWith("/api/")) api.push(url.pathname);
  });
  await page.goto("/");
  await expect(page.locator("article").first()).toBeVisible();
  expect(api).toEqual(["/api/eval/token"]);
  expect(
    await page
      .locator(".platter")
      .evaluate((el) => getComputedStyle(el).backgroundImage),
  ).toContain("/food/45a.webp");
});

test("lost response and failed refresh recover the same cart without replay", async ({
  page,
}) => {
  let posts = 0;
  await page.goto("/");
  const first = page.locator("article").first();
  const price = await first.locator("strong").innerText();
  let failure = true;
  await page.route("**/api/chat", async (route) => {
    if (route.request().method() === "POST") {
      posts++;
      const committed = await route.fetch();
      expect(committed.status()).toBe(200);
      return route.abort("connectionclosed");
    }
    if (failure)
      return route.fulfill({
        status: 503,
        json: { error: "SERVICE_UNAVAILABLE" },
      });
    return route.continue();
  });
  await first.locator('[aria-label^="Add "]').click();
  const reconnect = page.getByRole("button", { name: "Reconnect" });
  await expect(reconnect).toBeVisible({ timeout: 12000 });
  await expect(page.getByTestId("preview")).toHaveCount(0);
  failure = false;
  await reconnect.click();
  await expect(
    page.locator('button[aria-label="Open cart, 1 items"]'),
  ).toBeAttached();
  const cart = page.locator('button[aria-label="Open cart, 1 items"]');
  if (await cart.isVisible()) await cart.click();
  await expect(page.getByTestId("preview")).toContainText(price);
  expect(posts).toBe(1);
  await expect(page.getByTestId("tracking")).toHaveCount(0);
});

test("the plate follows a mouse but stays still with reduced motion", async ({
  page,
}) => {
  await page.goto("/");
  const hero = page.locator(".hero");
  const plate = page.locator(".platter");
  const transform = () =>
    plate.evaluate((el) => getComputedStyle(el).transform);
  await page.emulateMedia({ reducedMotion: "reduce" });
  const initial = await transform();
  await hero.hover({ position: { x: 15, y: 15 } });
  expect(await transform()).toEqual(initial);
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await hero.hover({ position: { x: 32, y: 65 } });
  await expect.poll(transform).not.toEqual(initial);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect.poll(transform).toEqual(initial);
});

test("rate-limited message keeps the draft without a second chat request", async ({
  page,
}) => {
  let requests = 0;
  await page.route("**/api/chat", async (route) => {
    requests++;
    await route.fulfill({ status: 429, json: { error: "RATE_LIMIT" } });
  });
  await page.goto("/");
  const box = page.getByLabel("Message Genie");
  await box.fill("Dinner for two");
  await box.press("Enter");
  await expect(page.getByRole("alert")).toContainText("Too many requests");
  await expect(box).toBeEditable();
  await expect(box).toHaveValue("Dinner for two");
  expect(requests).toBe(1);
});

test("the menu's font faces comply with same-origin delivery", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("heading", { name: /craving/i }).waitFor();
  const errors = await page.evaluate(async () => {
    await document.fonts.ready;
    return Array.from(document.fonts)
      .filter((face) => face.status === "error")
      .map((face) => face.family);
  });
  expect(errors).toEqual([]);
});

if (process.env.OFFICIAL === "1") {
  test("opening artwork is requested before menu data on two-column layouts", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 850 });
    await page.goto("/");
    await page.locator("article").first().waitFor();
    await page.waitForLoadState("networkidle");
    const stats = await page.evaluate(() => {
      const request = performance.getEntriesByType(
        "resource",
      ) as PerformanceResourceTiming[];
      const boot = request.find(
        (r) => new URL(r.name).pathname === "/api/eval/token",
      )!;
      return Array.from(document.querySelectorAll(".photo"))
        .slice(0, 2)
        .map((el) => {
          const url =
            getComputedStyle(el).backgroundImage.match(/url\("([^"]+)"\)/)![1];
          const records = request.filter((r) => r.name === url);
          return (
            records.length === 1 && records[0].startTime < boot.responseEnd
          );
        });
    });
    expect(stats).toEqual([true, true]);
  });
}
