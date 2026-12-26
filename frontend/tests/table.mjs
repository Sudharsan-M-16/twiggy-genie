// Independent three-diner browser oracle. Try every triple of the live menu.
// Never persist bearer tokens, personal data or the catalogue.
import assert from "node:assert/strict";
import { chromium } from "playwright";
import axe from "axe-core";
import { mkdir, writeFile } from "node:fs/promises";
const base = process.env.APP_URL ?? "http://localhost:8000";
assert(["http://localhost:8000", "https://13.239.133.4"].includes(base));
const folder = process.argv[2];
await mkdir(folder);
const browser = await chromium.launch();
const rows = [];
try {
  for (const [city, width] of [
    ["Bengaluru", 320],
    ["Chennai", 360],
    ["Pune", 390],
    ["Hyderabad", 430],
    ["Delhi", 768],
    ["Mumbai", 1024],
    ["Chennai", 1280],
    ["Bengaluru", 1440],
    ["Pune", 1920],
  ]) {
    const page = await browser.newPage({
      viewport: { width, height: 980 },
      reducedMotion: "reduce",
    });
    page.setDefaultTimeout(7000);
    const ready = await (await page.request.get(base + "/ready")).json();
    assert(
      ready.simulated &&
        ready.ready &&
        ready.release ===
          (base.startsWith("https") ? process.env.EXPECT_RELEASE : "local"),
    );
    await page.addInitScript({ content: axe.source });
    const wait = () =>
      page.waitForResponse((r) =>
        r.url().includes("/api/eval/token?discovery=true"),
      );
    let response = wait();
    await page.goto(base);
    await page.locator("article").first().waitFor();
    if (city !== "Chennai") {
      page.once("dialog", (d) => d.accept());
      response = wait();
      await page.getByLabel("Demo city").selectOption(city);
    }
    const {
      menu: { items },
      cart,
    } = await (await response).json();
    assert.equal(cart.items.length, 0);
    let posts = 0;
    page.on("request", (r) => {
      if (r.method() === "POST") posts++;
    });
    const combinations = [];
    for (const [index, a] of items.entries()) {
      for (let j = index + 1; j < items.length; j++) {
        const b = items[j];
        if (b.restaurant_id !== a.restaurant_id) continue;
        for (const c of items.slice(j + 1)) {
          if (c.restaurant_id !== a.restaurant_id) continue;
          const set = [a, b, c];
          if (
            new Set(set.map((x) => x.name.toLowerCase().split(" (")[0]))
              .size !== 3
          )
            continue;
          assert(
            set.every(
              (x) =>
                x.available &&
                x.city === city &&
                ["veg", "jain"].includes(x.kind) &&
                Array.isArray(x.allergens),
            ),
          );
          combinations.push({
            names: set.map((x) => x.name).sort(),
            kitchen: a.restaurant,
            price: set.reduce((s, x) => s + x.price_paise, 0),
            speed: Math.max(...set.map((x) => x.eta_minutes)),
            heat: Math.max(...set.map((x) => x.spice_level)),
            mild: set.some((x) => x.spice_level <= 1),
          });
        }
      }
    }
    await page.getByLabel("Compare dishes").click();
    await page
      .getByRole("button", { name: "Compare meals for two" })
      .press("Enter");
    await page.getByLabel("Compare one more portion").press("Enter");
    const panel = page.getByRole("region", { name: "Table for 3" });
    const mild = panel.getByRole("checkbox", { name: /one mild dish/i });
    const evidence = [];
    for (const required of [false, true]) {
      if (required) await mild.press("Space");
      assert.equal(await mild.isChecked(), required);
      const available = combinations.filter((x) => !required || x.mild);
      const valid = available.filter((x) => x.price <= cart.budget_paise);
      const result = {
        required,
        combinations: available.length,
        feasible: valid.length,
      };
      if (!available.length) {
        assert.match(await panel.innerText(), /No mix/);
      } else if (!valid.length) {
        const gap =
          Math.min(...available.map((x) => x.price)) - cart.budget_paise;
        assert((await panel.innerText()).includes("₹" + gap / 100 + " over"));
        result.shortfall = gap;
      } else {
        for (const [key, title] of [
          ["speed", "Soonest"],
          ["heat", "Mildest"],
          ["price", "Lowest total"],
        ]) {
          const button = panel.getByRole("button", { name: title });
          await button.press("Enter");
          assert.equal(await button.getAttribute("aria-pressed"), "true");
          const best = valid
            .slice()
            .sort((a, b) => a[key] - b[key] || a.price - b.price)[0];
          // The discovery feed interleaves kitchens and defers portion variants.
          // Compare the exact multiset and kitchen, independently of raw API order.
          const names = (
            await panel.locator(".pairDishes b").allTextContents()
          ).sort();
          const origin = await panel.locator(".pairTotal span").innerText();
          assert(
            valid.some(
              (x) =>
                x[key] === best[key] &&
                x.price === best.price &&
                origin === x.kitchen + " · " + x.speed + " min" &&
                JSON.stringify(x.names) === JSON.stringify(names),
            ),
          );
          assert(
            (await panel.locator(".pairTotal b").innerText()).startsWith(
              "₹" + best.price / 100 + " · ",
            ),
          );
          result[key] = best[key];
        }
      }
      const violations = await panel.evaluate(async (el) =>
        (
          await window.axe.run(el.closest(".comparison"), {
            runOnly: {
              type: "tag",
              values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
            },
          })
        ).violations.map((v) => v.id),
      );
      assert.deepEqual(violations, []);
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      evidence.push({ ...result, violations });
    }
    await page
      .locator(".comparison")
      .evaluate((el) =>
        window.scrollBy(0, el.getBoundingClientRect().top - 90),
      );
    await page.evaluate(() => document.fonts.ready.then(() => true));
    await page.screenshot({
      path: folder + "/table-" + width + ".jpg",
      quality: 89,
    });
    assert.equal(posts, 0);
    rows.push({ width, city, release: ready.release, posts, evidence });
    await page.close();
  }
  await writeFile(
    folder + "/table.json",
    JSON.stringify({ base, chromium: browser.version(), rows }, null, 2) + "\n",
    { flag: "wx" },
  );
} finally {
  await browser.close();
}
