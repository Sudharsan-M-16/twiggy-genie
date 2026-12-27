import { cartLine } from "./cart-line";
import { test, expect } from "./journey";
test("incognito browse, edit, decline, approve, track and cancel", async ({
  page,
}, info) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  const { name: dish, twice } = await cartLine(page);
  const btn = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  await expect(page.getByRole("heading", { name: /craving/i })).toBeVisible();
  await expect(btn(`Add ${dish}`)).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await page.screenshot({ path: info.outputPath("home.png") });
  await btn(`Add ${dish}`).click();
  await expect(btn("Yes, place order")).toBeVisible();
  await btn("Not now").click();
  await expect(btn("Yes, place order")).toHaveCount(0);
  await btn(`Increase ${dish}`).click();
  await expect(page.getByTestId("preview")).toContainText(twice);
  // Deliver the real confirmation events but hold the end of the stream.
  // A visible action must never silently drop a click while the guard is held.
  await page.evaluate(() => {
    const original = window.fetch;
    window.fetch = async (input, options) => {
      const response = await original(input, options);
      if (input !== "/api/chat" || options?.method !== "POST") return response;
      window.fetch = original;
      const closed = new Promise<void>((resolve) => {
        window.addEventListener("finish-receipt", () => resolve(), {
          once: true,
        });
      });
      const body = new TransformStream({ flush: () => closed });
      return new Response(response.body!.pipeThrough(body), response);
    };
  });
  const receipt = page.waitForResponse(
    (r) => r.request().method() === "POST" && r.url().endsWith("/api/chat"),
  );
  await btn("Yes, place order").click();
  await expect(btn("Cancel order")).toBeVisible();
  const events = (await (await receipt).text())
    .split("\n")
    .filter((line) => line.startsWith("data: "))
    .map((line) => JSON.parse(line.slice(6)));
  const placed = events.at(-1)?.order;
  expect(placed?.order_id).toBeTruthy();
  const reference = page.getByTestId("tracking").locator(".reference bdi");
  await expect(reference).toBeVisible();
  await expect(reference).toHaveText(placed.order_id);
  await expect(btn("Cancel order")).toBeDisabled({ timeout: 1500 });
  await page.evaluate(() => window.dispatchEvent(new Event("finish-receipt")));
  await expect(btn("Cancel order")).toBeEnabled();
  await btn("Cancel order").click();
  await expect(page.getByTestId("tracking")).toContainText(/cancelled/i);
  await expect(reference).toHaveText(placed.order_id);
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

test("host reviews a guest contribution but only host combines and checks out", async ({
  page,
  browser,
}, info) => {
  if (info.project.name === "mobile")
    await page.setViewportSize({ width: 320, height: 800 });
  await page.goto("/");
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true }).first();
  if (info.project.name === "mobile") await button("Open cart").click();
  await expect(page.locator("article").first()).toBeAttached({
    timeout: 12000,
  });
  await button("Group order").click();
  await button("Create invite").click();
  const link = await page.getByLabel("Invite link").inputValue();
  await expect(page.getByText(/Invite closes .* IST/)).toBeVisible();
  const guest = await browser.newPage();
  await guest.goto(link);
  const first = guest.locator("article").first();
  const price = await first.locator("strong").innerText();
  if (!process.env.OFFICIAL) expect(price).toBe("₹150");
  await first.locator('[aria-label^="Add "]').click();
  await guest.getByRole("button", { name: "Not now" }).click();
  await guest.getByRole("button", { name: "Share cart with host" }).click();
  await expect(guest.getByText(/Shared with host/)).toBeVisible();
  await button("Refresh guests").click();
  await expect(page.getByText(/Guest 1/)).toBeVisible();
  await expect(page.getByText(/Guest 1/)).toContainText(price);
  await expect(page.getByText("Guest subtotal " + price)).toBeVisible();
  await button("Combine carts").click();
  await expect(page.getByTestId("preview")).toContainText(price);
  await button("Yes, place order").click();
  await expect(page.getByTestId("tracking")).toContainText(/placed/i);
  await expect(guest.getByTestId("tracking")).toHaveCount(0);
  await guest.close();
});

test("open restaurant menu and see the real tool trace", async ({ page }) => {
  await page.goto("/");
  const menus = page.locator("article button.kitchen");
  await expect(menus.first()).toBeVisible({ timeout: 12000 });
  const selected =
    process.env.OFFICIAL === "1"
      ? await menus.first().getAttribute("aria-label")
      : "Menu for Copper Leaf Chennai";
  if (!selected) throw new Error("Missing restaurant name");
  await page
    .getByRole("button", { name: selected, exact: true })
    .first()
    .click();
  await page.locator("details.activity summary").click();
  await expect(page.getByText(/get_menu/)).toBeVisible();
  const labels = await menus.evaluateAll((nodes) =>
    nodes.map((n) => n.getAttribute("aria-label")),
  );
  expect(labels.length).toBeGreaterThan(0);
  expect(new Set(labels)).toEqual(new Set([selected]));
  if (process.env.OFFICIAL !== "1") {
    await expect(
      page.getByRole("button", { name: "Add Lemon Rice" }),
    ).toHaveCount(0);
  }
});

if (process.env.TEST_MODEL === "1" && !process.env.OFFICIAL) {
  test("natural-language order waits for approval and supports changes", async ({
    page,
  }, info) => {
    test.setTimeout(155000);
    await page.goto("/");
    const type = async (t: string) => {
      const box = page.getByLabel("Message Genie");
      await box.fill(t);
      await box.press("Enter");
      await expect(box).toHaveValue("", { timeout: 55000 });
    };
    await expect(
      page.getByRole("button", { name: "Add Pepper Idli" }),
    ).toBeVisible();
    await type(
      "Find spicy vegetarian food under ₹350 with no peanuts in 30 minutes",
    );
    await expect(page.getByText("Your matches")).toBeVisible();
    await type("Add the first one");
    await expect(page.getByTestId("preview")).toContainText("₹150");
    if (info.project.name === "mobile")
      await page.getByLabel("Close cart").click();
    await type("make it two");
    await expect(page.getByTestId("preview")).toContainText("₹300");
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    await page.screenshot({ path: info.outputPath("preview.png") });
    await page.getByRole("button", { name: "Yes, place order" }).click();
    await expect(page.getByTestId("tracking")).toContainText("₹300", {
      timeout: 12000,
    });
  });
}
