import { expect, test } from "./journey";

test("menu surfaces food and preserves touch targets through filtering", async ({
  page,
}, { project }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator("article").first()).toBeVisible();
  const phone = project.name === "mobile";
  for (const width of phone ? [390, 320, 430] : [768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 844 });
    const layout = await page.evaluate(() => {
      const controls = document.querySelectorAll(
        "header button, .prompts button, .composer button, .categories button, .menuActions button, .reading summary, .desc [aria-label^='Add ']",
      );
      return {
        narrow: Array.from(controls)
          .filter((el) => {
            const { width, height } = el.getBoundingClientRect();
            return width && (width < 44 || height < 44);
          })
          .map((el) => el.getAttribute("aria-label") || el.textContent),
        top: document.querySelector(".grid .photo")!.getBoundingClientRect()
          .top,
        width: document.documentElement.scrollWidth,
      };
    });
    const labels = await page.locator(".prompts button").allInnerTexts();
    expect(labels.map((text) => text.replace(/\s+/g, " "))).toEqual([
      "Spicy under ₹300",
      "Within 30 min",
      "For right now",
      "My usual",
    ]);
    expect(layout.narrow).toEqual([]);
    expect(layout.width).toBe(width);
    expect(layout.top).toBeLessThan(phone ? 680 : 840);
  }
  const spicy = page.getByRole("button", { name: "Spicy", exact: true });
  await spicy.focus();
  await page.keyboard.press("Space");
  await expect(spicy).toHaveAttribute("aria-pressed", "true");
  await page.getByRole("button", { name: "All", exact: true }).click();
  await expect(spicy).toHaveAttribute("aria-pressed", "false");
  await page.getByRole("button", { name: "Compare dishes" }).click();
  await expect(
    page.getByRole("button", { name: "Compare dishes" }),
  ).toHaveAttribute("aria-expanded", "true");
});

test("responsive cart keeps review at hand without submitting an order", async ({
  page,
}, { project }) => {
  await page.goto("/");
  const first = page.locator("article").first();
  const price = await first.locator("strong").innerText();
  await first.getByRole("button", { name: /^Add / }).click();
  await expect(page.getByTestId("preview")).toBeVisible();
  if (project.name === "desktop") {
    await expect(page.locator(".pocketCart")).toBeHidden();
    await expect(page.getByTestId("preview")).toContainText(price);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    return;
  }
  for (const width of [320, 390, 430]) {
    await page.setViewportSize({ width, height: 844 });
    const choices = page.getByTestId("preview").getByRole("button");
    const [accept, decline] = await choices.evaluateAll((buttons) =>
      buttons.map((el) => el.getBoundingClientRect().toJSON()),
    );
    expect(Math.min(accept.height, decline.height)).toBeGreaterThanOrEqual(44);
    expect(decline.top).toEqual(accept.top);
    expect(accept.right + 8).toBeLessThanOrEqual(decline.left);
    expect(decline.right).toBeLessThanOrEqual(width);
  }
  await page.getByLabel("Close cart").click();
  const shortcut = page.getByRole("button", { name: /View cart/ });
  await expect(shortcut).toBeInViewport();
  await expect(shortcut).toContainText(price);
  await shortcut.press("Enter");
  await expect(page.getByLabel("Close cart")).toBeFocused();
  await expect(page.getByTestId("tracking")).toHaveCount(0);
  await page.keyboard.press("Escape");
  await expect(shortcut).toBeFocused();
});

test("cards explain the kitchen boundary and return to review without writing", async ({
  page,
}) => {
  await page.goto("/");
  const cards = page.locator("article");
  const first = cards.first();
  const original = await first.locator(".dish").innerText();
  await first.locator("[aria-label^='Add ']").click();
  const preview = page.getByTestId("preview");
  await expect(preview).toContainText(original);
  const close = page.getByLabel("Close cart");
  if (await close.isVisible()) await close.click();
  const other = cards.filter({ hasText: /Different kitchen/ }).first();
  const edits: string[] = [];
  page.on("request", (r) => {
    if (r.url().endsWith("/chat")) edits.push(r.method());
  });
  await expect(other).toBeVisible();
  await expect(other.getByRole("button", { name: /^Add / })).toHaveCount(0);
  await other.getByRole("button", { name: /^Review cart/ }).click();
  await expect(preview).toBeInViewport();
  await expect(preview).toContainText("1 × " + original);
  await expect(page.getByTestId("tracking")).toHaveCount(0);
  expect(edits).toEqual([]);
});
test("an extra portion over the remaining budget shows the shortfall before a tap", async ({
  page,
}) => {
  await page.goto("/");
  const card = page
    .locator("article")
    .filter({ hasText: /₹(?:2[6-9]|[34]\d)\d/ })
    .first();
  const paise = Math.round(
    Number((await card.locator("strong").innerText()).replace("₹", "")) * 100,
  );
  await card.locator("[aria-label^='Add ']").click();
  await expect(page.getByTestId("preview")).toBeVisible();
  if (await page.getByLabel("Close cart").isVisible())
    await page.getByLabel("Close cart").click();
  await expect(card).toContainText("₹" + (2 * paise - 50000) / 100 + " over");
  await expect(
    card.getByRole("button", { name: /^Review cart/ }),
  ).toBeVisible();
});
