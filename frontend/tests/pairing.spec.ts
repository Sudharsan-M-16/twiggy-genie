import { test, expect } from "@playwright/test";
import type { Cart, Item } from "../src/api";
import { choosePair } from "../src/pairing";

function plate(
  name: string,
  price_paise: number,
  spice_level = 1,
  restaurant_id = "a",
  eta_minutes = 20,
): Item {
  return {
    dish_id: name,
    name,
    price_paise,
    restaurant_id,
    spice_level,
    eta_minutes,
    quantity: 1,
    restaurant: restaurant_id,
    rating: 4,
    cuisine: "North Indian",
    kind: "veg",
    allergens: [],
    available: true,
  };
}
const cart: Cart = {
  items: [],
  budget_paise: 50000,
  total_paise: 0,
  eta_minutes: 0,
  revision: 0,
};
const options = [
  plate("Idli", 7500, 4),
  plate("Idli (Combo)", 8000, 2),
  plate("Dosa", 9100),
  plate("Rice", 10400, 0, "b", 12),
  plate("Dal", 12000, 0, "b", 15),
];

test("pair suggestions use distinct families, one kitchen, exact balance and stable preferences", () => {
  const prior = JSON.stringify(options);
  const cheapest = choosePair(options, cart, 16600, "price");
  expect(cheapest?.items.map((x) => x.name)).toEqual(["Idli", "Dosa"]);
  expect(cheapest?.price).toBe(16600);
  for (const sort of ["speed", "heat"] as const) {
    const plan = choosePair(options, cart, 50000, sort);
    expect(plan?.items.map((x) => x.name)).toEqual(["Rice", "Dal"]);
    expect(plan?.minutes).toBe(15);
    expect(plan?.heat).toBe(0);
  }
  expect(JSON.stringify(options)).toBe(prior);
});

test("no pair ignores active cart, quantity, eligibility, or one-paise shortfall", () => {
  const existing = {
    ...cart,
    items: [{ ...options[3], quantity: 20 }],
    total_paise: 30000,
  };
  expect(choosePair(options, existing, 99999, "price")).toBeUndefined();
  expect(
    choosePair(options, { ...cart, error: "STALE" }, 50000, "price"),
  ).toBeUndefined();
  expect(choosePair(options.slice(0, 2), cart, 50000, "price")).toBeUndefined();
  expect(
    choosePair(
      [{ ...options[0], available: false }, options[2]],
      cart,
      50000,
      "price",
    ),
  ).toBeUndefined();
  const short = choosePair(
    options,
    { ...cart, budget_paise: 16599 },
    50000,
    "price",
  );
  expect(short?.shortfall).toBe(1);
  expect(short?.items).toBeUndefined();
  const current = { ...existing, items: [options[3]], total_paise: 27601 };
  expect(choosePair(options, current, 50000, "heat")?.shortfall).toBe(1);
});

test("compare two dishes from the live demo menu with no cart or ordinal changes", async ({
  page,
}) => {
  const response = page.waitForResponse((r) =>
    r.url().includes("eval/token?discovery=true"),
  );
  await page.goto("/");
  const rows: Item[] = (await (await response).json()).menu.items;
  const sums = rows.flatMap((x, i) =>
    rows
      .slice(i + 1)
      .filter(
        (y) =>
          x.restaurant_id === y.restaurant_id &&
          x.name.split(" (")[0] !== y.name.split(" (")[0],
      )
      .map((y) => x.price_paise + y.price_paise),
  );
  const posts: string[] = [];
  const names = page.locator("article .dish");
  await names.first().waitFor();
  const before = await names.allTextContents();
  await page.getByLabel("Compare dishes").click();
  page.on("request", (r) => {
    if (r.method() === "POST") posts.push(r.url());
  });
  await page.getByRole("button", { name: "Compare meals for two" }).click();
  await expect(page.getByLabel("Compare one more portion")).toBeFocused();
  const panel = page.getByRole("region", { name: "Two at one table" });
  await expect(panel).toBeVisible({ timeout: 1800 });
  const least = Math.min(...sums);
  if (least <= 50000) {
    await expect(panel).toContainText(
      "₹" + (least / 100).toLocaleString("en-IN"),
    );
    await panel.getByRole("button", { name: "Mildest" }).focus();
    await page.keyboard.press("Enter");
    await expect(
      panel.getByRole("button", { name: "Mildest" }),
    ).toHaveAttribute("aria-pressed", "true");
  } else if (Number.isFinite(least)) {
    await expect(panel).toContainText(
      "₹" + ((least - 50000) / 100).toLocaleString("en-IN") + " over",
    );
  } else {
    await expect(panel).toContainText("No two different dishes");
  }
  expect(await names.allTextContents()).toEqual(before);
  expect(posts).toEqual([]);
  await page.getByLabel("Compare one fewer portion").click();
  await expect(panel).toHaveCount(0);
});
