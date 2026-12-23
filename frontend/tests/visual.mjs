// Run with node tests/visual.mjs from frontend. Use a fresh output directory.
import { chromium } from "playwright";
import { mkdir, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";
const base = process.env.APP_URL ?? "http://localhost:8000";
const out = process.argv[2];
await mkdir(out);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(r.status());
  });
  page.on("pageerror", (e) => errors.push(e.name));
  await page.addInitScript(() => {
    window.lab = { lcp: 0, cls: 0 };
    new PerformanceObserver((entries) => {
      for (const e of entries.getEntries())
        window.lab.lcp = Math.round(e.startTime);
    }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver((entries) => {
      for (const e of entries.getEntries())
        if (!e.hadRecentInput) window.lab.cls += e.value;
    }).observe({ type: "layout-shift", buffered: true });
  });
  const layout = [],
    cities = [];
  for (const width of [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto(base);
    await page.locator("article").first().waitFor();
    await page.evaluate(() => document.fonts.ready);
    await page.waitForLoadState("networkidle");
    const sample = await page.evaluate(() => ({
      ...window.lab,
      width: innerWidth,
      scroll: document.documentElement.scrollWidth,
      height: document.documentElement.scrollHeight,
    }));
    assert.equal(sample.width, sample.scroll);
    layout.push(sample);
    await page.screenshot({
      path: out + "/" + width + ".jpg",
      quality: 85,
      fullPage: true,
    });
  }
  for (const city of await page.locator(".location option").allTextContents()) {
    await page.getByLabel("Demo city").selectOption(city);
    await page.locator(".location select:enabled").waitFor();
    const seen = [],
      restaurants = new Set(),
      families = new Set();
    let top;
    for (let i = 0; i < 8; i++) {
      const rows = await page
        .locator("article")
        .evaluateAll((nodes) =>
          nodes.map((n) => [
            n.querySelector(".dish").textContent.split(" (")[0],
            n.querySelector(".kitchen").textContent,
            getComputedStyle(n.querySelector(".photo")).backgroundImage.split(
              ",",
            )[0],
          ]),
        );
      for (const [dish, kitchen, art] of rows) {
        assert.match(art, /food\/\d+[ab]\.webp/);
        families.add(dish);
        restaurants.add(kitchen);
        seen.push(art);
      }
      if (!i) top = { families: families.size, kitchens: restaurants.size };
      const next = page.getByLabel("Next dishes");
      if (!(await next.count()) || (await next.isDisabled())) break;
      await next.click();
    }
    cities.push({
      city,
      top,
      cards: seen.length,
      images: new Set(seen).size,
      adjacent: seen.filter((v, i) => v === seen[i - 1]).length,
      kitchens: restaurants.size,
      families: families.size,
    });
  }
  const broken = await page.evaluate(async () => {
    let n = 0;
    for (let i = 0; i < 46; i++)
      for (const s of ["a", "b"]) {
        const img = new Image();
        img.src = "/food/" + i + s + ".webp";
        try {
          await img.decode();
        } catch {
          n++;
        }
      }
    return n;
  });
  const result = {
    base,
    chromium: browser.version(),
    layout,
    cities,
    broken,
    errors,
  };
  await writeFile(
    out + "/results.json",
    JSON.stringify(result, null, 2) + "\n",
  );
  console.log(JSON.stringify(result));
  assert.equal(broken, 0);
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
