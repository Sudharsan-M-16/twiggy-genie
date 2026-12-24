// Supplement visual.mjs with fresh, independent Chromium cache partitions.
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { writeFile } from "node:fs/promises";

const browser = await chromium.launch();
const base = process.env.APP_URL ?? "http://localhost:8000";
const rows = [];
try {
  for (const width of [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    await page.addInitScript(() => {
      window.sample = { cls: 0, lcp: null, interactions: [] };
      for (const type of [
        "largest-contentful-paint",
        "layout-shift",
        "event",
      ]) {
        new PerformanceObserver((list) => {
          for (const e of list.getEntries()) {
            if (type === "largest-contentful-paint") {
              window.sample.lcp = e.startTime;
              window.sample.element = e.element?.tagName ?? null;
              window.sample.target = e.element?.className || "";
            }
            if (type === "layout-shift" && !e.hadRecentInput)
              window.sample.cls += e.value;
            if (type === "event" && e.interactionId)
              window.sample.interactions.push(e.duration);
          }
        }).observe({
          type,
          buffered: true,
          ...(type === "event" ? { durationThreshold: 16 } : {}),
        });
      }
    });
    await page.goto(base);
    await page.locator("article").first().waitFor();
    await page.waitForLoadState("networkidle");
    const filters = page.getByRole("button", { name: "Filters", exact: true });
    await filters.click();
    assert.equal(await filters.getAttribute("aria-expanded"), "true");
    await filters.press("Enter");
    assert.equal(await filters.getAttribute("aria-expanded"), "false");
    await page.evaluate(
      () =>
        new Promise((resolve) =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
    );
    const stats = await page.evaluate(() => {
      const resources = performance.getEntriesByType("resource");
      return {
        ...window.sample,
        width: innerWidth,
        waterfall: resources
          .filter((r) => /\.(css|js|webp|woff2)$|eval\/token/.test(r.name))
          .map((r) => [
            new URL(r.name).pathname,
            r.nextHopProtocol,
            Math.round(r.startTime),
            Math.round(r.responseStart),
            Math.round(r.responseEnd),
          ]),
        transferred: resources.reduce((n, r) => n + r.transferSize, 0),
        api: resources.filter((r) =>
          new URL(r.name).pathname.startsWith("/api/"),
        ).length,
        hero: resources.find((r) => r.name.endsWith("/food/45a.webp"))
          ?.encodedBodySize,
        js: resources
          .filter((r) => r.name.endsWith(".js"))
          .reduce((n, r) => n + r.encodedBodySize, 0),
      };
    });
    assert.equal(stats.api, 1);
    assert.ok(stats.hero > 0 && stats.hero < 50000);
    assert.ok(stats.lcp > 0);
    rows.push(stats);
    await page.close();
  }
  await writeFile(
    process.argv[2],
    JSON.stringify({ base, chromium: browser.version(), rows }, null, 2) + "\n",
    { flag: "wx" },
  );
} finally {
  await browser.close();
}
