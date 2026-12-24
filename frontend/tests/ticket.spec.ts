import { expect, test } from "@playwright/test";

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
  test.skip(!process.env.OFFICIAL, "Official Chennai first page");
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
