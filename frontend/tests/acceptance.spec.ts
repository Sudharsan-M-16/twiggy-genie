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

test("reload restores the account, then logout survives reload", async ({
  page,
  browser,
  baseURL,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Sign in" }).first().click();
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  await form.getByLabel("Email").fill("refresh" + Date.now() + "@example.org");
  await form.getByLabel("Password").fill("temporary-fixture-" + Date.now());
  await form.getByLabel("Address").fill("Demo street");
  await form.getByLabel(/Keep me signed in/).check();
  await form.getByRole("button", { name: "Register" }).click();
  const profile = page.getByRole("button", { name: "My profile" });
  await expect(profile).toBeVisible();
  const guests: string[] = [];
  page.on("request", (r) => {
    if (r.url().includes("/api/eval/token")) guests.push(r.method());
  });
  await page.reload();
  await expect(profile).toBeVisible({ timeout: 2000 });
  expect(guests).toEqual([]);
  // Recreate a browser with persistent cookies only. Never write the session to disk.
  const cookies = (await page.context().cookies()).filter((c) => c.expires > 0);
  expect(
    cookies.some((c) => c.httpOnly && c.secure && c.sameSite === "Strict"),
  ).toBe(true);
  const restart = await browser.newContext({ baseURL });
  try {
    await restart.addCookies(cookies);
    const tab = await restart.newPage();
    await tab.goto("/");
    await expect(tab.getByRole("button", { name: "My profile" })).toBeVisible();
  } finally {
    await restart.close();
  }
  await profile.click();
  await form.getByText("Sign out").click();
  await expect(
    page.getByRole("button", { name: "Sign in" }).first(),
  ).toBeVisible();
  await page.reload();
  await expect(page.locator("article").first()).toBeVisible();
  await expect(profile).toHaveCount(0);
});

test("Google sign-in is gated, keeps email as a fallback and rejects unexpected redirects", async ({
  page,
}) => {
  await page.route("**/api/google/config", (route) =>
    route.fulfill({ json: { enabled: true } }),
  );
  await page.route("**/api/google/start?remember=true", (route) =>
    route.fulfill({ json: { url: "https://example.org/" } }),
  );
  await page.goto("/#login-error");
  const login = page.getByRole("dialog");
  await expect(login.getByRole("alert")).toContainText("Google");
  await login.getByLabel(/Keep me signed in/).check();
  await login.getByRole("button", { name: "Continue with Google" }).click();
  await expect(login.getByRole("alert")).toContainText("Try again");
  await expect(login.getByLabel("Email")).toBeEditable();
  expect(new URL(page.url()).pathname).toBe("/");
});

test("Hindi dictation keeps its language through edits and plays the reviewed reply without ordering", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognition {
      lang = "";
      onresult!: (e: { results: { transcript: string }[][] }) => void;
      start() {
        document.body.dataset.heard = this.lang;
        this.onresult({ results: [[{ transcript: "place my order" }]] });
      }
      abort() {}
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
    Object.defineProperty(window, "SpeechSynthesisUtterance", {
      value: class {
        constructor(public text: string) {}
      },
    });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        getVoices() {
          return [
            { lang: "hi-IN", localService: false, name: "cloud" },
            { lang: "en-IN", localService: true, name: "english" },
            { lang: "hi_IN", localService: true, name: "hindi" },
          ];
        },
        speak(s: SpeechSynthesisUtterance) {
          document.body.dataset.read = JSON.stringify([
            s.text,
            s.lang,
            s.voice?.name,
            s.rate,
          ]);
        },
        cancel() {
          delete document.body.dataset.read;
        },
      },
    });
  });
  await page.goto("/");
  await page
    .locator("article")
    .first()
    .getByRole("button", { name: /^Add / })
    .click();
  const preview = page.getByTestId("preview");
  await expect(preview).toBeVisible();
  const close = page.getByRole("button", { name: "Close cart" });
  if (await close.isVisible()) await close.click();
  const voice = page.getByLabel("Voice language");
  const hindiLoaded = () =>
    page.evaluate(async () => {
      await document.fonts.ready;
      return [...document.fonts].some(
        (face) =>
          face.family.includes("Noto Sans Devanagari") &&
          face.status === "loaded",
      );
    });
  expect(await hindiLoaded()).toBe(false);
  await voice.selectOption("hi-IN");
  await page.getByRole("button", { name: "Dictate message" }).click();
  const box = page.getByLabel("Message Genie");
  await expect(box).toHaveValue("place my order");
  await expect(page.locator("body")).toHaveAttribute("data-heard", "hi-IN");
  await box.fill("Place my order now.");
  await voice.selectOption("en-IN");
  const sent = page.waitForResponse(
    (r) => r.url().endsWith("/api/chat") && r.request().method() === "POST",
  );
  await box.press("Enter");
  const answer = await sent;
  const events = (await answer.text())
    .split("\n")
    .filter((l) => l.startsWith("data: "))
    .map((l) => JSON.parse(l.slice(6)));
  expect(events.filter((e) => e.type === "start").map((e) => e.name)).toEqual([
    "view_cart",
    "preview_order",
  ]);
  expect(events.at(-1)?.preview).toBeTruthy();
  expect(events.at(-1)?.order).toBeFalsy();
  if (await close.isVisible()) await close.click();
  const reply = page.locator(".reply").last();
  await expect(reply).toContainText("ऑर्डर");
  await expect(reply).toHaveAttribute("lang", "hi");
  expect(await hindiLoaded()).toBe(true);
  expect(answer.request().postDataJSON()).toMatchObject({
    text: "Place my order now.",
    input_mode: "dictated",
    voice_locale: "hi-IN",
  });
  await page.getByRole("button", { name: "Read reply" }).last().click();
  const details = await page.locator("body").getAttribute("data-read");
  expect(JSON.parse(details!)).toEqual([
    (await reply.innerText()).trim(),
    "hi-IN",
    "hindi",
    0.96,
  ]);
  await page.getByRole("button", { name: "Stop playback" }).click();
  await expect(page.locator("body")).not.toHaveAttribute("data-read", /.+/);
  await expect(page.getByTestId("tracking")).toHaveCount(0);
});
