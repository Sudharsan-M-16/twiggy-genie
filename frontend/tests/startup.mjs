// Compare built variants with identical local Chromium network emulation.
import { chromium } from "playwright";
import assert from "node:assert/strict";
const browser = await chromium.launch();
try {
  for (const width of [390, 430, 768, 390, 430, 768]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    const session = await page.context().newCDPSession(page);
    await session.send("Network.enable");
    await session.send("Network.emulateNetworkConditions", {
      offline: false,
      latency: 240,
      downloadThroughput: 240000,
      uploadThroughput: 120000,
    });
    await page.addInitScript(() =>
      new PerformanceObserver(
        (l) => (window.lcp = l.getEntries().at(-1).startTime),
      ).observe({ type: "largest-contentful-paint", buffered: true }),
    );
    await page.goto("http://localhost:8000");
    await page.locator("article").first().waitFor();
    await page.waitForLoadState("networkidle");
    const stats = await page.evaluate(() => {
      const resources = performance.getEntriesByType("resource");
      const api = resources.filter((x) => x.name.includes("/api/eval/token"));
      const app = resources
        .filter((x) => x.name.endsWith(".js"))
        .sort((a, b) => b.decodedBodySize - a.decodedBodySize)[0];
      return {
        width: innerWidth,
        lcp: window.lcp,
        api: api.length,
        tokenStart: Math.round(api[0].startTime),
        tokenEnd: Math.round(api[0].responseEnd),
        bundleEnd: Math.round(app.responseEnd),
      };
    });
    console.log(JSON.stringify(stats));
    assert.equal(stats.api, 1);
    await page.close();
  }
} finally {
  await browser.close();
}
