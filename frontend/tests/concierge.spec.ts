import { expect, test } from "./journey";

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

test("interrupted and denied voice input cannot replace a draft or grant consent", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognition {
      onerror!: () => void;
      onresult!: (value: unknown) => void;
      start() {
        document.addEventListener(
          "late-result",
          () => this.onresult({ results: [[{ transcript: "yes" }]] }),
          { once: true },
        );
        document.addEventListener("permission-denied", () => this.onerror(), {
          once: true,
        });
      }
      abort() {}
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        cancel() {
          document.body.dataset.speech = "stopped";
        },
        speak(s: SpeechSynthesisUtterance) {
          document.body.dataset.speech = s.text;
        },
      },
    });
  });
  await page.goto("/");
  await page.locator("article").first().locator('[aria-label^="Add "]').click();
  await expect(page.getByTestId("preview")).toBeVisible();
  const close = page.getByRole("button", { name: "Close cart" });
  if (await close.isVisible()) await close.click();
  const reply = await page.locator(".reply").last().innerText();
  await page.getByRole("button", { name: "Read reply" }).last().click();
  await expect(page.locator("body")).toHaveAttribute(
    "data-speech",
    reply.trim(),
  );
  const stop = page.getByRole("button", { name: "Stop playback" });
  await expect(stop).toBeVisible({ timeout: 2000 });
  await stop.click();
  await expect(page.locator("body")).toHaveAttribute("data-speech", "stopped");
  await page.getByRole("button", { name: "Read reply" }).last().click();
  await expect(stop).toBeVisible();
  const input = page.getByLabel("Message Genie");
  await input.fill("Wait");
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.url().endsWith("/api/chat") && r.method() === "POST")
      requests.push(r.method());
  });
  const mic = page.getByRole("button", { name: "Dictate message" });
  await mic.click();
  await expect(page.locator("body")).toHaveAttribute("data-speech", "stopped");
  await page.getByRole("button", { name: "End voice input" }).click();
  await page.evaluate(() => document.dispatchEvent(new Event("late-result")));
  await expect(input).toHaveValue("Wait");
  await mic.click();
  await page.evaluate(() =>
    document.dispatchEvent(new Event("permission-denied")),
  );
  await expect(page.getByRole("alert")).toContainText("microphone permission");
  await expect(input).toBeEditable();
  await expect(input).toHaveValue("Wait");
  await expect(page.getByTestId("preview")).toBeAttached();
  expect(requests).toEqual([]);
});

test("portion comparison prices visible rows without changing the cart", async ({
  page,
}) => {
  await page.goto("/");
  const cards = page.locator("article");
  const first = cards.first();
  const unit = Number(
    (await first.locator("strong").innerText()).replace(/[^0-9.]/g, ""),
  );
  await page.getByLabel("Compare dishes").click();
  const plus = page.getByRole("button", { name: "Compare one more portion" });
  await expect(plus).toBeVisible({ timeout: 1500 });
  const posts: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST") posts.push(r.method());
  });
  await plus.focus();
  await page.keyboard.press("Enter");
  const comparison = page.getByRole("region", {
    name: "Compare visible options",
  });
  await expect(comparison.getByRole("status")).toContainText("2 portions");
  const firstRow = comparison.locator("tbody tr").first();
  await expect(firstRow).toContainText(
    "₹" + (2 * unit).toLocaleString("en-IN"),
  );
  await expect(firstRow).toContainText(/over|left|exact fit/i);
  await expect(first.locator("strong")).toContainText(
    "₹" + unit.toLocaleString("en-IN"),
  );
  expect(posts).toEqual([]);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await page.getByRole("button", { name: "Compare one fewer portion" }).click();
  await expect(comparison.getByRole("status")).toContainText("1 portion");
});

test("an interrupted mic cannot listen behind sign-in or insert a late approval", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognizer {
      onstart!: () => void;
      onresult!: (event: unknown) => void;
      start() {
        this.onstart();
        document.addEventListener(
          "late",
          () => this.onresult({ results: [[{ transcript: "yes" }]] }),
          { once: true },
        );
      }
      abort() {
        document.body.dataset.mic = "off";
      }
    }
    Object.defineProperty(window, "SpeechRecognition", { value: Recognizer });
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: undefined,
    });
  });
  await page.goto("/");
  const input = page.getByLabel("Message Genie");
  await input.fill("Keep this draft");
  const mic = page.getByRole("button", { name: "Speak to Genie" });
  await expect(mic).toBeEnabled({ timeout: 2500 });
  await mic.click();
  await expect(page.getByRole("heading", { name: /listening/i })).toBeVisible();
  await page
    .getByRole("button", { name: "Sign in", exact: true })
    .first()
    .click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await expect(page.locator("body")).toHaveAttribute("data-mic", "off");
  await page.evaluate(() => document.dispatchEvent(new Event("late")));
  await page.keyboard.press("Escape");
  await expect(input).toHaveValue("Keep this draft");
  await expect(input).toBeEditable();
  await expect(page.getByTestId("preview")).toHaveCount(0);
});
test("empty and overlong transcripts leave an editable draft intact", async ({
  page,
}) => {
  await page.addInitScript(() => {
    let attempt = 0;
    class Recognition {
      onresult!: (event: unknown) => void;
      start() {
        this.onresult({
          results: attempt++ === 0 ? [] : [[{ transcript: "a".repeat(701) }]],
        });
      }
      abort() {}
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
  });
  await page.goto("/");
  const input = page.getByLabel("Message Genie");
  await input.fill("tea");
  for (const reason of [/didn.t catch/i, /shorter/i]) {
    await page.getByRole("button", { name: "Dictate message" }).click();
    await expect(page.getByRole("alert")).toContainText(reason, {
      timeout: 1800,
    });
    await expect(input).toHaveValue("tea");
    await expect(input).toBeEditable();
    await expect(page.getByTestId("preview")).toHaveCount(0);
  }
});
