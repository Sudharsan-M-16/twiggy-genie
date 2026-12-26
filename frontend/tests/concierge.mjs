// Only exercise the local or explicitly selected Twiggy simulator. Voice is an injected browser event, not physical audio.
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
const dir = process.argv[2];
await mkdir(dir);
const base = process.env.APP_URL ?? "http://localhost:8000";
assert(["http://localhost:8000", "https://13.239.133.4"].includes(base));
const browser = await chromium.launch();
try {
  for (const width of [1440, 390]) {
    const page = await browser.newPage({
      viewport: { width, height: width === 390 ? 844 : 960 },
    });
    await page.addInitScript(() => {
      class Recognition {
        start() {
          this.onstart();
          document.addEventListener(
            "draft",
            () =>
              this.onresult({
                results: [[{ transcript: "Show vegetarian lunch under ₹400" }]],
              }),
            { once: true },
          );
        }
        abort() {}
      }
      Object.defineProperty(window, "webkitSpeechRecognition", {
        value: Recognition,
      });
    });
    async function capture(stage, fullPage = false) {
      await page.waitForTimeout(420);
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await page.screenshot({
        path: dir + "/" + stage + "-" + width + ".jpg",
        fullPage,
        quality: 91,
      });
    }
    const ready = await page.request.get(base + "/ready");
    const info = await ready.json();
    assert(info.simulated && info.ready);
    if (base.startsWith("https"))
      assert.equal(info.release, process.env.EXPECT_RELEASE);
    await page.goto(base);
    await page.locator("article").first().waitFor();
    await page.waitForLoadState("networkidle");
    await capture("welcome");
    await capture("discover", true);
    await page
      .getByRole("button", { name: "Sign in", exact: true })
      .first()
      .click();
    await capture("auth");
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "Speak to Genie" }).click();
    await capture("voice-simulated");
    await page.evaluate(() => document.dispatchEvent(new Event("draft")));
    await page.getByLabel("Message Genie").press("Enter");
    await page
      .getByRole("heading", { name: "Your matches" })
      .waitFor({ timeout: 17000 });
    await page.evaluate(() => scrollTo(0, 0));
    await capture("conversation", true);
    await page.getByLabel("Compare dishes").click();
    await page.locator(".menuTitle").scrollIntoViewIfNeeded();
    await page
      .getByRole("button", { name: "Compare one more portion" })
      .click();
    await capture("compare", true);
    await page.getByLabel("Compare dishes").click();
    await page
      .locator("article")
      .first()
      .locator('[aria-label^="Add "]')
      .click();
    await page.getByTestId("preview").waitFor();
    if (width > 820) await page.evaluate(() => scrollTo(0, 0));
    await capture("checkout");
    await page.getByRole("button", { name: "Yes, place order" }).click();
    await page.getByTestId("tracking").waitFor();
    await page.getByTestId("tracking").scrollIntoViewIfNeeded();
    await capture("tracking");
    await page.getByRole("button", { name: "Cancel order" }).click();
    await page
      .getByTestId("tracking")
      .getByText("Cancelled", { exact: true })
      .first()
      .waitFor();
    await page.close();
  }
} finally {
  await browser.close();
}
