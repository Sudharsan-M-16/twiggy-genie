import { test, expect } from "@playwright/test";
import type { Cart, Item } from "../src/api";
import { choosePair, chooseTable } from "../src/pairing";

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

test("a mixed table matches exhaustive selections at every attainable threshold", () => {
  const rows = [
    plate("Dal", 6201, 3, "a", 22),
    plate("Dal (Large)", 6802, 0, "a", 23),
    plate("Rice", 8001, 3, "a", 21),
    plate("Idli", 8900, 2, "a", 22),
    plate("Vada", 9100, 2, "a", 25),
    plate("Dosa", 8500, 1, "a", 45),
    plate("Poha", 6900, 1, "b", 16),
    plate("Paratha", 7400, 2, "b", 12),
    plate("Raita", 10000, 2, "b", 11),
    plate("Puri", 10600, 3, "b", 23),
  ];
  for (const n of [2, 3, 4, 5, 6]) {
    const sets: Item[][] = [];
    for (let bits = 1; bits < 2 ** rows.length; bits++) {
      const a = rows.filter((_, i) => bits & (1 << i));
      if (
        a.length === n &&
        a.every((x) => x.restaurant_id === a[0].restaurant_id) &&
        new Set(a.map((x) => x.name.split(" (")[0])).size === n
      )
        sets.push(a);
    }
    for (const mild of [true, false]) {
      const feasible = sets
        .filter((a) => !mild || a.some((x) => x.spice_level <= 1))
        .map((a) => ({
          price: a.reduce((v, x) => v + x.price_paise, 0),
          speed: Math.max(...a.map((x) => x.eta_minutes)),
          heat: Math.max(...a.map((x) => x.spice_level)),
        }));
      for (const cap of new Set([
        50000,
        ...feasible.flatMap((x) => [x.price, x.price - 1]),
      ])) {
        for (const key of ["speed", "price", "heat"] as const) {
          const pick = chooseTable(rows, cart, cap, key, n, mild);
          const best = feasible
            .filter((x) => x.price <= cap)
            .sort((a, b) => a[key] - b[key] || a.price - b.price)[0];
          if (!feasible.length) expect(pick).toBeUndefined();
          else if (!best)
            expect(pick).toEqual({
              shortfall: Math.min(...feasible.map((x) => x.price)) - cap,
            });
          else {
            expect(pick?.items).toHaveLength(n);
            if (!pick?.items) throw Error("Missing mix");
            expect(new Set(pick.items.map((x) => x.restaurant_id)).size).toBe(
              1,
            );
            expect(
              new Set(pick.items.map((x) => x.name.split(" (")[0])).size,
            ).toBe(n);
            if (mild)
              expect(pick.items.some((x) => x.spice_level <= 1)).toBe(true);
            expect({
              price: pick.price,
              speed: pick.minutes,
              heat: pick.heat,
            }).toEqual(best);
          }
        }
      }
    }
  }
});

test("one mild portion respects the active cart, cap and meal ETA", () => {
  const base = [
    plate("A", 1234, 4),
    plate("B", 1500, 3),
    plate("C", 4100, 1),
    plate("D", 2300, 2),
  ];
  const locked = {
    ...cart,
    items: [{ ...base[0], quantity: 20 }],
    total_paise: 24680,
    eta_minutes: 42,
  };
  expect(
    chooseTable(
      [...base, plate("E", 1, 1, "b")],
      locked,
      32579,
      "price",
      3,
      true,
    ),
  ).toEqual({ shortfall: 1 });
  expect(
    chooseTable(base, locked, 32580, "speed", 3, true)?.items?.map(
      (x) => x.name,
    ),
  ).toEqual(["B", "C", "D"]);
  expect(chooseTable(base, locked, 32580, "speed", 3, true)?.minutes).toBe(42);
  expect(
    chooseTable(base.slice(0, 2), cart, 50000, "price", 2, true),
  ).toBeUndefined();
});

test("a third diner can ask for one mild dish without posting or reordering results", async ({
  page,
}) => {
  await page.goto("/");
  const cards = page.locator("article .dish");
  await cards.first().waitFor();
  const before = await cards.allTextContents();
  const posts: string[] = [];
  await page.getByLabel("Compare dishes").click();
  page.on("request", (r) => {
    if (r.method() === "POST") posts.push(r.method());
  });
  await page
    .getByRole("button", { name: "Compare meals for two" })
    .press("Enter");
  await page.getByLabel("Compare one more portion").press("Enter");
  const table = page.getByRole("region", { name: "Table for 3" });
  await expect(table).toBeVisible({ timeout: 2000 });
  const mild = table.getByRole("checkbox", { name: /one mild dish/i });
  await mild.press("Space");
  await expect(mild).toBeChecked();
  const lines = table.locator(".pairDishes > div");
  if (await lines.count()) {
    await expect(lines).toHaveCount(3);
    await expect(table.locator(".pairDishes")).toContainText(/Spice [01]\/5/);
  } else await expect(table).toContainText(/over|No mix/);
  await expect(
    page.getByRole("table", { name: "Visible dishes" }),
  ).toBeVisible();
  expect(await cards.allTextContents()).toEqual(before);
  expect(posts).toEqual([]);
});
