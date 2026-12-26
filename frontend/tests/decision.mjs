// Evaluate the demo's actual authenticated menu in memory. Store only aggregates.
// Run from frontend with APP_URL and (for public evidence) EXPECT_RELEASE.
import { chromium } from "playwright";
import axe from "axe-core";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
const base = process.env.APP_URL ?? "http://localhost:8000";
assert(["http://localhost:8000", "https://13.239.133.4"].includes(base));
const folder = process.argv[2];
await mkdir(folder);
const browser = await chromium.launch();
const out = [];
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
      viewport: { width, height: 930 },
      reducedMotion: "reduce",
    });
    const info = await (await page.request.get(base + "/ready")).json();
    assert(
      info.simulated &&
        info.ready &&
        info.release ===
          (base.startsWith("https") ? process.env.EXPECT_RELEASE : "local"),
    );
    await page.addInitScript({ content: axe.source });
    const response = () =>
      page.waitForResponse((r) =>
        r.url().includes("/api/eval/token?discovery=true"),
      );
    let source = response();
    await page.goto(base);
    await page.locator("article").first().waitFor();
    if (city !== "Chennai") {
      page.once("dialog", async (d) => d.accept());
      source = response();
      await page.getByLabel("Demo city").selectOption(city);
    }
    const {
      menu: { items },
      cart,
    } = await (await source).json();
    assert(items.length > 1 && !cart.items.length);
    const pairs = [];
    for (const a of items) {
      assert(
        a.available && ["veg", "jain"].includes(a.kind) && a.city === city,
      );
      for (const b of items) {
        if (
          a.dish_id >= b.dish_id ||
          a.restaurant_id !== b.restaurant_id ||
          a.name.replace(/ \(.*/, "") === b.name.replace(/ \(.*/, "")
        )
          continue;
        pairs.push({
          a,
          b,
          price: a.price_paise + b.price_paise,
          speed: Math.max(a.eta_minutes, b.eta_minutes),
          heat: Math.max(a.spice_level, b.spice_level),
        });
      }
    }
    const valid = pairs.filter((p) => p.price <= cart.budget_paise);
    const requests = [];
    page.on("request", (r) => {
      if (r.method() === "POST") requests.push(r.method());
    });
    await page.getByLabel("Compare dishes").click();
    await page
      .getByRole("button", { name: "Compare meals for two" })
      .press("Enter");
    const region = page.getByRole("region", { name: "Two at one table" });
    await region.waitFor({ timeout: 4500 });
    const results = {};
    if (!valid.length) {
      const gap = Math.min(...pairs.map((p) => p.price)) - cart.budget_paise;
      assert(
        pairs.length
          ? (await region.innerText()).includes("₹" + gap / 100 + " over")
          : (await region.innerText()).includes("No two different dishes"),
      );
      results.shortfall = gap;
    } else {
      for (const [key, title] of [
        ["price", "Lowest total"],
        ["speed", "Soonest"],
        ["heat", "Mildest"],
      ]) {
        const btn = region.getByRole("button", { name: title });
        await btn.press("Enter");
        assert.equal(await btn.getAttribute("aria-pressed"), "true");
        const best = valid
          .slice()
          .sort((a, b) => a[key] - b[key] || a.price - b.price)[0];
        const names = await region.locator(".pairDishes b").allTextContents();
        const price = (await region.locator(".pairTotal b").innerText()).split(
          " · ",
        )[0];
        assert.equal(price, "₹" + best.price / 100);
        assert(
          valid.some(
            (p) =>
              p[key] === best[key] &&
              p.price === best.price &&
              names.includes(p.a.name) &&
              names.includes(p.b.name) &&
              p.a.restaurant !== "",
          ),
        );
        results[key] = best[key];
      }
      await region.getByRole("button", { name: "Lowest total" }).click();
    }
    const findings = await region.evaluate(async (el) =>
      (
        await window.axe.run(el.closest(".comparison"), {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => [v.id, v.nodes[0].target]),
    );
    assert.deepEqual(findings, []);
    assert.deepEqual(requests, []);
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await page.locator(".comparison").evaluate((el) =>
      window.scrollTo({
        top: el.getBoundingClientRect().top + scrollY - 160,
        behavior: "instant",
      }),
    );
    // Check the actual CSS food layer. A loaded logo fallback can mask a
    // pending or broken thumbnail, especially after a change of priority.
    const images = await region
      .locator(".pairDishes .thumb")
      .evaluateAll(async (nodes) =>
        Promise.all(
          nodes.map(async (node) => {
            const css = getComputedStyle(node).backgroundImage;
            const url = css.match(/^url\("([^"]+)"\)/)?.[1];
            if (!url || new URL(url).origin !== location.origin)
              throw new Error("Missing local meal artwork");
            const image = new Image();
            image.src = url;
            await image.decode();
            return new URL(url).pathname;
          }),
        ),
      );
    assert.equal(images.length, valid.length ? 2 : 0);
    for (const path of images) assert.match(path, /^\/food\/\d+[ab]\.webp$/);
    await page.evaluate(() => document.fonts.ready.then(() => true));
    await page.screenshot({
      path: folder + "/pair-" + width + ".jpg",
      quality: 90,
    });
    out.push({
      release: info.release,
      width,
      city,
      dishes: items.length,
      pairs: pairs.length,
      feasible: valid.length,
      results,
      findings,
      images,
      posts: requests.length,
    });
    console.log(city, width, valid.length);
    await page.close();
  }
  await writeFile(
    folder + "/comparison.json",
    JSON.stringify({ base, chromium: browser.version(), rows: out }, null, 2) +
      "\n",
    { flag: "wx" },
  );
} finally {
  await browser.close();
}
