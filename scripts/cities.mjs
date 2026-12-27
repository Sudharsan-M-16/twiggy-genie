// Run after npm ci in frontend. No signup, chat, cart changes or order calls.
// Keep each temporary guest token inside the page and out of the receipt.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const { chromium } = createRequire(
  new URL("../frontend/package.json", import.meta.url),
)("playwright");

const origin = "https://13.239.133.4";
const release = "dcf657784711";
const cities = ["Chennai", "Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"];
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  async function checkRelease() {
    const response = await page.request.get(origin + "/ready");
    assert.equal(response.status(), 200);
    const status = await response.json();
    assert.equal(status.release, release);
    assert.equal(status.simulated, true);
    assert.equal(status.ready, true);
    assert.equal(status.model, "available");
  }
  await checkRelease();
  const rows = [];
  const city = page.getByLabel("Demo city");
  for (const name of cities) {
    const [response] = await Promise.all([
      page.waitForResponse(
        (r) =>
          r.url().startsWith(origin + "/api/eval/token?") &&
          r.request().method() === "POST",
      ),
      rows.length ? city.selectOption(name) : page.goto(origin + "/"),
    ]);
    assert.equal(response.status(), 200);
    const { menu, cart } = await response.json();
    assert.ok(menu.ok && menu.items.length > 0);
    assert.ok(menu.items.every((item) => item.city === name));
    assert.ok(cart.ok && cart.items.length === 0);
    await page.waitForFunction((name) => {
      const select = document.querySelector(".location select");
      return (
        select?.value === name &&
        !select.disabled &&
        document.querySelector("article .dish")
      );
    }, name);
    assert.deepEqual(await city.locator("option").allTextContents(), cities);
    const visible = await page.locator("article .dish").allInnerTexts();
    assert.ok(
      visible.length > 0 &&
        visible.every((dish) =>
          menu.items.some((item) => item.name === dish.trim()),
        ),
    );
    rows.push({
      city: name,
      eligibleReturned: menu.items.length,
      visible: visible.length,
      allInCity: true,
      cartEmpty: true,
    });
  }
  await checkRelease();
  console.log(
    JSON.stringify(
      {
        at: new Date().toISOString(),
        origin,
        release,
        viewport: page.viewportSize(),
        browser: browser.version(),
        rows,
      },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
