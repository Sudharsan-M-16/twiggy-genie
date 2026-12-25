import { expect, test } from "@playwright/test";

test("orb distinguishes permission, active microphone, and editable Hindi transcription", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognition {
      lang = "";
      onstart!: () => void;
      onresult!: (e: { results: { transcript: string }[][] }) => void;
      start() {
        document.addEventListener("listening", () => this.onstart(), {
          once: true,
        });
        document.addEventListener(
          "finish",
          () =>
            this.onresult({
              results: [
                [
                  {
                    transcript:
                      this.lang === "hi-IN" ? "शाकाहारी भोजन" : "veg food",
                  },
                ],
              ],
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
  const posts: string[] = [];
  page.on("request", (r) => {
    if (r.url().endsWith("/chat") && r.method() === "POST")
      posts.push(r.method());
  });
  await page.goto("/");
  await page
    .getByLabel("Voice language")
    .selectOption("hi-IN", { timeout: 3500 });
  await page.getByRole("button", { name: "Speak to Genie" }).click();
  await expect(
    page.getByRole("heading", { name: /microphone/i }),
  ).toBeVisible();
  await page.evaluate(() => document.dispatchEvent(new Event("listening")));
  await expect(page.getByRole("heading", { name: /listening/i })).toBeVisible();
  await page.evaluate(() => document.dispatchEvent(new Event("finish")));
  await expect(page.getByLabel("Message Genie")).toHaveValue("शाकाहारी भोजन");
  expect(posts).toEqual([]);
});

test("only static artwork gets a short cache lifetime", async ({ request }) => {
  const image = await request.get("/food/37a.webp");
  expect(image.status()).toBe(200);
  expect(image.headers()["cache-control"]).toBe("public, max-age=300");
  for (const path of ["/", "/ready", "/food/999a.webp"]) {
    const response = await request.get(path);
    expect(response.headers()["cache-control"]).toBe("no-store");
  }
});

test("comparison retains visible order, price and restaurant identity", async ({
  page,
}) => {
  await page.goto("/");
  const cards = page.locator("article");
  await cards.first().waitFor();
  const names = await cards.locator(".dish").allTextContents();
  await page
    .getByRole("button", { name: "Compare dishes" })
    .click({ timeout: 3000 });
  const rows = page
    .getByRole("table", { name: "Visible dishes" })
    .locator("tbody tr");
  await expect(rows).toHaveCount(names.length);
  for (const [i, name] of names.entries()) {
    await expect(rows.nth(i)).toContainText(name);
    await expect(rows.nth(i)).toContainText(
      await cards.nth(i).locator("strong").innerText(),
    );
    await expect(rows.nth(i)).toContainText(
      await cards.nth(i).locator(".kitchen").innerText(),
    );
  }
  expect(await cards.locator(".dish").allTextContents()).toEqual(names);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("tracking shows the actual purchase instead of an empty-cart balance", async ({
  page,
}) => {
  await page.goto("/");
  const first = page.locator("article").first();
  const name = await first.locator(".dish").innerText();
  await first.locator('[aria-label^="Add "]').click();
  await page.getByRole("button", { name: "Yes, place order" }).click();
  const order = page.getByTestId("tracking");
  await expect(order).toContainText(name, { timeout: 3000 });
  await expect(page.getByTestId("balance")).toHaveCount(0);
  await page.getByRole("button", { name: "Cancel order" }).click();
  await expect(order).toContainText("Cancelled");
});
