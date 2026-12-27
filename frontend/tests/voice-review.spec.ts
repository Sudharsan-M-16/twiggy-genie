import { expect, test } from "./journey";

test("reset clears the submitted form and menu but keeps the profile", async ({
  page,
}) => {
  await page.goto("/");
  const first = page.locator("article").first();
  await expect(first).toBeVisible();
  const name = await first.locator(".dish").innerText();
  await page.getByRole("button", { name: "Filters", exact: true }).click();
  const query = page.getByLabel("Search dishes");
  const limit = page.getByLabel("Maximum rupees");
  await query.fill("no match here");
  await limit.fill("105");
  await page.locator("form.filters button.primary").click();
  await expect(page.locator(".contextLine")).toContainText("105");
  await page.getByRole("button", { name: "Reset filters" }).click();
  await expect(page.locator(".contextLine")).toContainText("500");
  await expect(first.locator(".dish")).toHaveText(name);
  expect(await query.inputValue()).toBe("");
  expect(await limit.inputValue()).toBe("");
});

test("an active microphone can finish, discard or escape without sending", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognition {
      onstart!: () => void;
      onresult!: (e: unknown) => void;
      start() {
        this.onstart();
        document.addEventListener(
          "late",
          () => this.onresult({ results: [[{ transcript: "yes" }]] }),
          { once: true },
        );
      }
      abort() {}
      stop() {
        this.onresult({ results: [[{ transcript: "new draft" }]] });
      }
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
  });
  await page.goto("/");
  const input = page.getByLabel("Message Genie");
  await input.fill("keep this draft");
  const sends: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" && r.url().endsWith("/api/chat"))
      sends.push(r.method());
  });
  for (const command of ["discard", "escape", "finish"]) {
    await page.getByRole("button", { name: "Dictate message" }).click();
    const discard = page.getByRole("button", { name: "Discard recording" });
    await expect(discard).toBeVisible({ timeout: 1200 });
    expect((await discard.boundingBox())!.height).toBeGreaterThanOrEqual(44);
    if (command === "discard") await discard.click();
    else if (command === "escape") await page.keyboard.press("Escape");
    else await page.getByRole("button", { name: "Stop listening" }).click();
    await page.evaluate(() => document.dispatchEvent(new Event("late")));
    await expect(input).toHaveValue(
      command === "finish" ? "new draft" : "keep this draft",
    );
    await expect(input).toBeFocused();
    expect(sends).toEqual([]);
  }
});

test("Hindi review and selectable local playback preserve the original order", async ({
  page,
}) => {
  await page.addInitScript(() => {
    // The browser's native utterance accepts only native SpeechSynthesisVoice
    // objects. The fixture supplies the voices and the utterance as a pair.
    Object.defineProperty(window, "SpeechSynthesisUtterance", {
      value: class {
        constructor(public text: string) {}
      },
    });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        getVoices: () => [
          {
            name: "Remote",
            voiceURI: "remote",
            lang: "hi-IN",
            localService: false,
          },
          { name: "Asha", voiceURI: "one", lang: "hi_IN", localService: true },
          { name: "Ravi", voiceURI: "two", lang: "hi-IN", localService: true },
        ],
        speak(u: SpeechSynthesisUtterance) {
          document.body.dataset.read = JSON.stringify([
            u.text,
            u.lang,
            u.voice?.voiceURI,
            u.rate,
          ]);
        },
        cancel() {
          delete document.body.dataset.read;
        },
      },
    });
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: class {
        onresult!: (e: { results: { transcript: string }[][] }) => void;
        start() {
          this.onresult({ results: [[{ transcript: "haan" }]] });
        }
        abort() {}
      },
    });
  });
  await page.goto("/");
  const card = page.locator("article").first();
  await expect(card).toBeVisible();
  await page.getByLabel("Voice language").selectOption("hi-IN");
  await page
    .getByText("Playback settings", { exact: true })
    .click({ timeout: 2500 });
  const choices = page.getByLabel("Device voice");
  await expect(choices).not.toContainText("Remote");
  await choices.selectOption({ label: "Ravi" });
  await page.getByLabel("Reading speed").selectOption("0.85");
  await page.getByText("Playback settings", { exact: true }).click();
  await card.getByRole("button", { name: /^Add / }).click();
  await expect(page.getByTestId("preview")).toBeVisible();
  const close = page.getByRole("button", { name: "Close cart" });
  if (await close.isVisible()) await close.click();
  const answer = page.locator(".reply").last();
  await expect(answer).toContainText("ऑर्डर");
  await expect(answer).toHaveAttribute("lang", "hi");
  await page.getByRole("button", { name: "Read reply" }).last().click();
  const spoken = await page.locator("body").getAttribute("data-read");
  expect(JSON.parse(spoken!)).toEqual([
    (await answer.innerText()).trim(),
    "hi-IN",
    "two",
    0.85,
  ]);
  await page.getByRole("button", { name: "Stop playback" }).click();
  await expect(page.locator("body")).not.toHaveAttribute("data-read", /.+/);
  const sent = page.waitForRequest(
    (r) => r.method() === "POST" && r.url().endsWith("/api/chat"),
  );
  await page.getByRole("button", { name: "Dictate message" }).click();
  const box = page.getByLabel("Message Genie");
  await expect(box).toHaveValue("haan");
  await box.press("Enter");
  expect((await sent).postDataJSON()).toMatchObject({
    input_mode: "dictated",
    voice_locale: "hi-IN",
  });
  await expect(page.getByTestId("preview")).toBeVisible();
  await expect(page.locator(".reply").last()).toContainText(
    /Voice input cannot approve|आवाज़|आवाज/,
  );
  await expect(page.getByTestId("tracking")).toHaveCount(0);
});

test("spoken prices preserve paise, high-value prompts and unknown messages", async () => {
  const { replyText, speakable } = await import("../src/voice");
  expect(speakable("₹2,000.01", true)).toBe("2000 रुपये और 1 पैसा");
  expect(speakable("₹299.99", false)).toBe("299 rupees and 99 paise");
  const source =
    "Above ₹2,000. Approve ₹2,000.01 separately to place this order.";
  expect(replyText(source, "hi-IN")).toContain("₹2,000.01");
  expect(replyText(source, "en-IN")).toBe(source);
  expect(replyText(source + " More text", "hi-IN")).toBe(source + " More text");
  expect(
    replyText("Ye options aapke filters se match karte hain.", "hi-IN"),
  ).toContain("व्यंजन");
  const miss =
    "No eligible matches for 2 servings with your current filters and ₹337.00 remaining. Would you like to choose a different dish from these alternatives?";
  const output = replyText(miss, "hi-IN");
  expect(output).toContain("₹337.00");
  expect(output).toContain("2 सर्विंग");
  expect(output).toContain("कोई मेल नहीं");
});
if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  test("a Roman transcript can be read in Hindi without replacing the source", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(page.locator("article").first()).toBeVisible();
    const fetched = () =>
      page.evaluate(
        () =>
          performance
            .getEntriesByType("resource")
            .filter((r) => r.name.includes("noto-sans-devanagari")).length,
      );
    expect(await fetched()).toBe(0);
    await page.getByLabel("Voice language").selectOption("hi-IN");
    const box = page.getByLabel("Message Genie");
    await box.fill("Mujhe Rs 300 ke andar Jain khana dikhao.");
    await box.press("Enter");
    const reply = page.locator(".reply").last();
    await expect(reply).toContainText("व्यंजन", { timeout: 25000 });
    await page.evaluate(() => document.fonts.ready);
    expect(await fetched()).toBe(1);
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    await page.getByLabel("Voice language").selectOption("en-IN");
    await expect(reply).toContainText("aapke filters");
  });
}
