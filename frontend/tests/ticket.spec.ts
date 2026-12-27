import { expect, test } from "./journey";
import { cartLine } from "./cart-line";

test("ticket binds kitchen, line total, remaining spend and local expiry to the review", async ({
  page,
}) => {
  await page.clock.install();
  await page.goto("/");
  const card = page.locator("article").first();
  const restaurant = await card.locator(".kitchen").getAttribute("aria-label");
  const price = Number(
    (await card.locator("strong").innerText()).replace(/[^0-9.]/g, ""),
  );
  await card.locator('[aria-label^="Add "]').click();
  const ticket = page.locator("aside");
  await expect(ticket.getByTestId("preview")).toBeVisible();
  await expect(ticket.getByTestId("active-kitchen")).toHaveText(
    restaurant!.slice(9),
  );
  await expect(ticket.getByTestId("balance")).toContainText(
    "₹" + (500 - price),
  );
  await expect(ticket.getByRole("status").first()).toContainText(
    "Ready to review",
  );
  await page.clock.fastForward(610000);
  await expect(
    ticket.getByRole("button", { name: "Yes, place order" }),
  ).toHaveCount(0);
  await expect(ticket.getByText("Preview expired")).toBeVisible();
  await expect(
    ticket.getByRole("button", { name: "Review order" }),
  ).toBeVisible();
  expect(await ticket.evaluate((e) => e.scrollWidth <= e.clientWidth)).toBe(
    true,
  );
});

test("a refused quantity change explains the limit inside the ticket", async ({
  page,
}) => {
  await page.goto("/");
  const card = page
    .locator("article")
    .filter({ hasText: /₹(?:2[6-9]|[34]\d)\d/ })
    .first();
  await card.locator('[aria-label^="Add "]').click();
  const ticket = page.locator("aside");
  await expect(ticket.getByTestId("preview")).toBeVisible();
  const initial = await ticket.getByTestId("balance").innerText();
  await ticket.locator('[aria-label^="Increase "]').click();
  await expect(ticket.getByRole("alert")).toContainText("over your limit");
  expect(await ticket.getByTestId("balance").innerText()).toEqual(initial);
  await expect(ticket.getByTestId("preview")).toHaveCount(0);
});

test("built demo overlaps session discovery with the application bundle", async ({
  page,
}) => {
  await page.route("**/assets/index-*.js", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 400));
    await route.continue();
  });
  await page.goto("/");
  await page.locator("article").first().waitFor();
  const result = await page.evaluate(() => {
    const entries = performance.getEntriesByType(
      "resource",
    ) as PerformanceResourceTiming[];
    const bundle = entries.find(
      (x) => x.name.includes("/assets/index-") && x.name.endsWith(".js"),
    );
    const sessions = entries.filter((x) => x.name.includes("/api/eval/token"));
    return {
      count: sessions.length,
      overlap: !bundle || sessions[0].startTime < bundle.responseEnd,
    };
  });
  expect(result).toEqual({ count: 1, overlap: true });
});

test("a second client changing a displayed cart prevents stale clearing", async ({
  page,
}) => {
  await page.goto("/");
  const line = await cartLine(page);
  const adding = page.waitForRequest("**/api/chat");
  await page
    .getByRole("button", { name: "Add " + line.name, exact: true })
    .first()
    .click();
  await expect(page.getByTestId("preview")).toBeVisible();
  const original = await adding;
  const auth = await original.headerValue("authorization");
  if (!auth) throw new Error("No guest session available");
  const write = await page.request.post("/api/tools/add_to_cart", {
    headers: { Authorization: auth },
    data: { dish_id: original.postDataJSON().dish_id, quantity: 1 },
  });
  const changed = await write.json();
  expect(changed.ok).toBe(true);
  const clearing = page.waitForRequest("**/api/chat");
  const ticket = page.locator("aside");
  await ticket.getByRole("button", { name: "Clear cart" }).click();
  const cmd = (await clearing).postDataJSON();
  expect(cmd.expected_revision).toBe(changed.revision - 1);
  await expect(ticket.getByRole("alert")).toContainText("cart changed");
  await expect(ticket.getByTestId("preview")).toHaveCount(0);
  const check = await page.request.post("/api/tools/view_cart", {
    headers: { Authorization: auth },
    data: {},
  });
  const current = await check.json();
  expect(current.revision).toBe(changed.revision);
  expect(current.items[0].quantity).toBe(2);
});
