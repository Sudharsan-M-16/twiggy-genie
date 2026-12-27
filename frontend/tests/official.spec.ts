import { test, expect } from "./journey";
if (process.env.OFFICIAL === "1") {
  test("official menu, trace, consent, tracking stream and repeat", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(page.locator("article").first()).toBeVisible({
      timeout: 12000,
    });
    const button = (name: string) =>
      page.getByRole("button", { name, exact: true }).first();
    await button("For right now").click();
    await expect(page.getByText("Your matches")).toBeVisible({
      timeout: 15000,
    });
    await page.locator("details.activity summary").click();
    await expect(page.getByText(/search_restaurants/).first()).toBeVisible();
    const card = page.locator("article").first();
    const total = await card.locator("strong").innerText();
    const dish = await card.locator(".dish").innerText();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await card.locator('[aria-label^="Add "]').click();
    await expect(page.getByTestId("preview")).toContainText(total, {
      timeout: 12000,
    });
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    const stream = page.waitForResponse(
      (r) => r.url().endsWith("/events") && r.status() === 200,
    );
    await button("Yes, place order").click();
    await stream;
    await expect(page.locator(".reached").first()).toHaveText(/placed/i);
    if (await page.getByLabel("Close cart").isVisible())
      await page.getByLabel("Close cart").click();
    await button("My usual").click();
    await expect(page.getByText(/From your last order/)).toBeVisible({
      timeout: 12000,
    });
    await expect(page.locator("article .dish").first()).toContainText(dish);
  });
}

if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  for (const [dish, text, ceiling] of [
    ["Jain", "Mujhe Rs 300 ke andar Jain khana dikhao.", 300],
    ["Paneer", "Bhai Mujhe Rs 200 ke andar spicy Paneer dishes dikhao.", 200],
  ] as const) {
    test(`Hindi microphone with a Roman transcript returns eligible ${dish} results`, async ({
      page,
    }) => {
      await page.addInitScript((transcript) => {
        class Recognition {
          onresult!: (e: { results: { transcript: string }[][] }) => void;
          start() {
            this.onresult({ results: [[{ transcript }]] });
          }
          abort() {}
        }
        Object.defineProperty(window, "webkitSpeechRecognition", {
          value: Recognition,
        });
      }, text);
      await page.goto("/");
      await expect(page.getByLabel("Demo city")).toHaveValue("Chennai");
      await page.getByLabel("Voice language").selectOption("hi-IN");
      await page.getByRole("button", { name: "Dictate message" }).click();
      const box = page.getByLabel("Message Genie");
      await expect(box).toHaveValue(text);
      const result = page.waitForResponse(
        (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
      );
      await box.press("Enter");
      const response = await result;
      expect(response.status()).toBe(200);
      const events = (await response.text())
        .split("\n")
        .filter((s) => s.startsWith("data: "))
        .map((s) => JSON.parse(s.slice(6)));
      expect(
        events.filter((e) => e.type === "start").map((e) => e.name),
      ).toEqual(["view_cart", "restrict_cart", "search_restaurants"]);
      const state = events.at(-1);
      expect(state.type).toBe("done");
      expect(state.cart.items).toEqual([]);
      expect(state.cart.budget_paise).toBe(ceiling * 100);
      expect(state.candidates.length).toBeGreaterThan(0);
      for (const item of state.candidates) {
        expect(item.price_paise).toBeLessThanOrEqual(ceiling * 100);
        if (dish === "Jain") expect(item.kind).toBe("jain");
        else {
          expect(item.name).toMatch(/paneer/i);
          expect(["veg", "jain"]).toContain(item.kind);
          expect(item.spice_level).toBeGreaterThanOrEqual(4);
        }
      }
      await expect(page.locator(".reply").last()).toContainText("मेल खाते हैं");
      await expect(page.getByText("Your matches")).toBeVisible();
    });
  }

  test("mixed language chat previews exact quantities and tracks only after haan", async ({
    page,
  }) => {
    test.setTimeout(180000);
    await page.goto("/");
    const city = page.getByLabel("Demo city");
    await city.selectOption("Delhi");
    await expect(
      page.getByText("Delhi", { exact: true }).first(),
    ).toBeAttached();
    await expect(city).toHaveValue("Delhi", { timeout: 12000 });
    const box = page.getByLabel("Message Genie");
    const say = async (text: string) => {
      await box.fill(text);
      await expect(
        page.getByRole("button", { name: "Send", exact: true }),
      ).toBeEnabled();
      const submitted = page.waitForResponse(
        (r) =>
          r.request().method() === "POST" &&
          new URL(r.url()).pathname === "/api/chat",
      );
      await box.press("Enter");
      expect((await submitted).status(), "Chat transport status").toBe(200);
      await expect(box).toHaveValue("", { timeout: 55000 });
    };
    await say("Mujhe 500 se kam mein veg dikhao, bina doodh");
    await expect(page.getByText(/aapke filters/)).toBeVisible();
    const price = Number(
      (
        await page.locator("article").first().locator("strong").innerText()
      ).replace(/[^0-9.]/g, ""),
    );
    expect(price).toBeGreaterThan(0);
    expect(price * 2).toBeLessThan(500);
    const preview = page.getByTestId("preview");
    const close = async () => {
      const btn = page.getByLabel("Close cart");
      if (await btn.isVisible()) await btn.click();
    };
    await say("Pehla add karo");
    await expect(preview).toContainText("₹" + price);
    await close();
    await say("Do kar do");
    await expect(preview).toContainText("₹" + price * 2);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    await close();
    await say("haan");
    await expect(page.getByTestId("tracking")).toBeVisible();
    await expect(page.getByTestId("tracking")).toContainText("₹" + price * 2);
    await page.getByRole("button", { name: "Cancel order" }).click();
    await expect(page.getByTestId("tracking")).toContainText("Cancelled", {
      timeout: 15000,
    });
  });
}

if (process.env.OFFICIAL === "1") {
  test("keyboard fallback without speech APIs never submits a draft", async ({
    page,
  }) => {
    await page.addInitScript(() => {
      Reflect.deleteProperty(window, "webkitSpeechRecognition");
      Reflect.deleteProperty(window, "SpeechRecognition");
      Reflect.deleteProperty(window, "speechSynthesis");
    });
    const posts: string[] = [];
    page.on("request", (r) => {
      if (r.method() === "POST" && r.url().endsWith("/api/chat"))
        posts.push("turn");
    });
    await page.goto("/");
    const box = page.getByLabel("Message Genie");
    await expect(box).toBeEditable({ timeout: 12000 });
    await expect(page.getByLabel("Dictate message")).toHaveCount(0);
    await box.focus();
    await page.keyboard.type("yes");
    await expect(box).toHaveValue("yes");
    expect(posts).toHaveLength(0);
    await page.keyboard.press("Control+a");
    await page.keyboard.press("Backspace");
    await page.getByRole("button", { name: "For right now" }).press("Enter");
    await expect(page.getByText("Your matches")).toBeVisible({
      timeout: 12000,
    });
    await expect(page.getByLabel("Read reply")).toHaveCount(0);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    expect(posts).toHaveLength(1);
  });
}

if (process.env.OFFICIAL === "1") {
  test("a high total needs a separate exact-amount decision", async ({
    page,
  }) => {
    test.setTimeout(120000);
    await page.goto("/");
    await expect(page.locator("article").first()).toBeVisible({
      timeout: 12000,
    });
    await page.getByRole("button", { name: "Sign in" }).first().click();
    const form = page.getByRole("dialog");
    await form.getByText("Create account").first().click();
    await form
      .getByLabel("Email")
      .fill("high-demo-" + Date.now() + "@example.org");
    await form.getByLabel("Password").fill("test-only-" + crypto.randomUUID());
    await form.getByLabel("Address").fill("Example road");
    await form.getByLabel(/Default budget/).fill("8000");
    await form.getByRole("button", { name: "Register" }).click();
    await expect(page.getByRole("button", { name: "My profile" })).toBeVisible({
      timeout: 12000,
    });
    const card = page.locator("article").first();
    const price = Number(
      (await card.locator("strong").innerText()).replace(/[^0-9.]/g, ""),
    );
    expect(price).toBeGreaterThan(100);
    await card.locator('[aria-label^="Add "]').click();
    const preview = page.getByTestId("preview");
    const count = Math.floor(2000 / price) + 1;
    for (let i = 1; i < count; i++) {
      await expect(preview).toContainText(i + " ×", { timeout: 12000 });
      const response = page.waitForResponse(
        (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
      );
      await page
        .getByRole("button", { name: /^Increase / })
        .first()
        .click();
      expect((await response).status(), "Quantity edit transport status").toBe(
        200,
      );
    }
    await expect(preview).toContainText("Extra approval required", {
      timeout: 12000,
    });
    await page.getByRole("button", { name: "Yes, place order" }).click();
    const extra = page.getByRole("button", {
      name: "Confirm high total of ₹" + (count * price).toLocaleString("en-IN"),
    });
    await expect(extra).toBeVisible({ timeout: 12000 });
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    await extra.click();
    await expect(page.getByTestId("tracking")).toContainText(
      "₹" + (count * price).toLocaleString("en-IN"),
      { timeout: 12000 },
    );
    const cancelled = page.waitForResponse(
      (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
    );
    await page.getByRole("button", { name: "Cancel order" }).click();
    const response = await cancelled;
    expect(response.request().postDataJSON().action).toBe("cancel");
    expect(response.status(), "Cancellation transport status").toBe(200);
    await expect(page.getByTestId("tracking")).toContainText("Cancelled", {
      timeout: 12000,
    });
  });
}
