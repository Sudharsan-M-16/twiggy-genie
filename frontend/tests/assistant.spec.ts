import { test, expect } from "./journey";
import axe from "axe-core";
import { cartLine } from "./cart-line";

test("guest continues without signing up and dictated consent is held for review", async ({
  page,
}) => {
  await page.addInitScript(() => {
    class Recognition {
      onresult!: (e: { results: { transcript: string }[][] }) => void;
      start() {
        this.onresult({ results: [[{ transcript: "haan" }]] });
      }
      abort() {}
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
  });
  await page.goto("/");
  const dish = await cartLine(page);
  await page
    .getByRole("button", { name: "Sign in", exact: true })
    .first()
    .click();
  await page.getByRole("button", { name: "Continue as guest" }).click();
  await page
    .getByRole("button", { name: "Add " + dish.name, exact: true })
    .first()
    .click();
  await expect(page.getByTestId("preview")).toBeVisible();
  const close = page.getByRole("button", { name: "Close cart" });
  if (await close.isVisible()) await close.click();
  await page.getByRole("button", { name: "Dictate message" }).click();
  const input = page.getByLabel("Message Genie");
  await expect(input).toHaveValue("haan");
  await input.press("Enter");
  await expect(page.getByTestId("preview")).toBeVisible();
  await expect(page.getByTestId("tracking")).toHaveCount(0);
  if (await close.isVisible()) await close.click();
  await expect(page.getByText(/Voice input cannot approve/)).toHaveCount(1);
});

test("registered owner reviews one external order then revokes the connection", async ({
  page,
}) => {
  test.skip(
    !!process.env.APP_URL &&
      !/^http:\/\/(localhost|127\.0\.0\.1):/.test(process.env.APP_URL),
    "Local isolated accounts only",
  );
  await page.addInitScript({ content: axe.source });
  await page.goto("/#assistant");
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  await form
    .getByLabel("Email")
    .fill("connection-" + Date.now() + "@example.org");
  await form.getByLabel("Password").fill("local-only-" + Date.now());
  await form.getByLabel("Address").fill("Demo street");
  await form.getByRole("button", { name: "Register" }).click();
  await form.getByRole("button", { name: "Create connection" }).click();
  const key = await form.getByLabel("One-time token").inputValue();
  expect(key.startsWith("tg_")).toBeTruthy();
  const run = async (name: string, args = {}) => {
    const r = await page.request.post("/mcp", {
      headers: {
        Authorization: "Bearer " + key,
        Accept: "application/json, text/event-stream",
      },
      data: {
        jsonrpc: "2.0",
        id: 1,
        method: "tools/call",
        params: { name, arguments: args },
      },
    });
    if (r.status() === 401) return { error: "revoked" };
    return (await r.json()).result.structuredContent;
  };
  const dish_id = (await run("search_restaurants", { max_price: 500 })).items[0]
    .dish_id;
  await run("add_to_cart", { dish_id, request_id: "portion" });
  const { confirmation_id } = await run("preview_order");
  expect((await run("place_order", { confirmation_id })).error).toBe(
    "OWNER_APPROVAL_REQUIRED",
  );
  await form.getByRole("button", { name: "Refresh review" }).click();
  await expect(form.getByRole("button", { name: /Approve ₹/ })).toBeVisible();
  const issues = await page.evaluate(async () =>
    (
      await window.axe.run(document.querySelector("dialog")!, {
        runOnly: {
          type: "tag",
          values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
        },
      })
    ).violations.map((v) => v.id),
  );
  expect(issues).toEqual([]);
  await form.getByRole("button", { name: /Approve ₹/ }).click();
  await expect(form.getByText(/Approved for this cart/)).toBeVisible();
  await form.getByRole("button", { name: "Withdraw approval" }).click();
  await expect(form.getByText(/Approval withdrawn/)).toBeVisible();
  expect((await run("place_order", { confirmation_id })).error).toBe(
    "OWNER_APPROVAL_REQUIRED",
  );
  const again = await run("preview_order");
  await form.getByRole("button", { name: "Refresh review" }).click();
  await form.getByRole("button", { name: "Decline request" }).click();
  await expect(form.getByText(/Request declined/)).toBeVisible();
  expect(
    (await run("place_order", { confirmation_id: again.confirmation_id }))
      .error,
  ).toBe("OWNER_APPROVAL_REQUIRED");
  const last = await run("preview_order");
  await form.getByRole("button", { name: "Refresh review" }).click();
  await form.getByRole("button", { name: /Approve ₹/ }).click();
  await expect(form.getByText(/Approved for this cart/)).toBeVisible();
  expect(
    (await run("place_order", { confirmation_id: last.confirmation_id }))
      .status,
  ).toBe("PLACED");
  await form.getByText("Lower spending limits").click();
  await form.getByLabel("Per day").fill("1");
  await form.getByRole("button", { name: "Save lower limits" }).click();
  await expect(form.getByText(/₹0 left today/)).toBeVisible();
  expect(
    (await run("add_to_cart", { dish_id, request_id: "after-sale" })).ok,
  ).toBe(true);
  expect((await run("preview_order")).error).toBe("DAILY_LIMIT");
  await form.getByRole("button", { name: "Revoke access" }).click();
  await expect(
    form.getByRole("button", { name: "Create connection" }),
  ).toBeVisible();
  expect((await run("view_cart")).error).toBe("revoked");
  await expect(
    form
      .getByRole("region", { name: "Orders through assistants" })
      .getByText("Manual token"),
  ).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(form).toHaveCount(0);
  await expect(page.getByTestId("tracking")).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});

test("home screen launch icons work without a private response cache", async ({
  page,
}) => {
  await page.goto("/");
  const url = await page.locator("link[rel=manifest]").getAttribute("href");
  expect(url).toBeTruthy();
  const manifest = await (await page.request.get(url!)).json();
  expect(manifest.display).toBe("standalone");
  expect(manifest.start_url).toBe("/");
  for (const size of [192, 512]) {
    const image = manifest.icons.find(
      (x: { sizes: string }) => x.sizes === size + "x" + size,
    );
    expect(
      await page.evaluate(async (path) => {
        const i = new Image();
        i.src = path;
        await i.decode();
        return [i.naturalWidth, i.naturalHeight];
      }, image.src),
    ).toEqual([size, size]);
  }
  expect(
    await page.evaluate(async () =>
      navigator.serviceWorker
        ? (await navigator.serviceWorker.getRegistrations()).length
        : 0,
    ),
  ).toBe(0);
});

test("OAuth shows verified destination and requires a separate review", async ({
  page,
  baseURL,
}) => {
  test.skip(
    !/^http:\/\/(localhost|127\.0\.0\.1):/.test(baseURL ?? ""),
    "Loopback only",
  );
  const callback = "http://127.0.0.1:6274/oauth/callback";
  const issuer = new URL(baseURL!).origin;
  const start =
    "/oauth/authorize?" +
    new URLSearchParams({
      client_id: "twiggy-local",
      redirect_uri: callback,
      resource: issuer + "/mcp",
      response_type: "code",
      state: "opaque",
      code_challenge_method: "S256",
      code_challenge: "a".repeat(43),
    });
  await page.route(callback + "**", (r) =>
    r.fulfill({ contentType: "text/plain", body: "Return to client" }),
  );
  await page.addInitScript({ content: axe.source });
  await page.goto(start);
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  const email = "oauth-" + Date.now() + "@example.org";
  const password = "local-only-" + Date.now();
  async function identify() {
    await form.getByLabel("Email").fill(email);
    await form.getByLabel("Password").fill(password);
  }
  async function signIn() {
    await identify();
    await form.getByRole("button", { name: "Sign in", exact: true }).click();
  }
  await identify();
  await form.getByLabel("Address").fill("Demo street");
  await form.getByRole("button", { name: "Register" }).click();
  await expect(form.getByText("Connect Local MCP client?")).toBeVisible();
  await expect(form.getByText(/127.0.0.1:6274/)).toBeVisible();
  await expect(
    form.getByRole("button", { name: "Allow access" }),
  ).toBeDisabled();
  await form.getByRole("button", { name: "Decline" }).click();
  await page.waitForURL(callback + "**");
  expect(new URL(page.url()).searchParams.get("error")).toBe("access_denied");
  // Exercise approval with an expired browser session as well as an active one.
  await page.context().clearCookies();
  await page.goto(start);
  await signIn();
  await form.getByLabel("Per order").fill("250");
  await form.getByLabel("Per day").fill("400");
  expect(
    await page.evaluate(async () =>
      (
        await window.axe.run("dialog[open]", {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => v.id),
    ),
  ).toEqual([]);
  await form.getByLabel("Also limit any 24 hours").check();
  await form.getByRole("checkbox", { name: /I started this request/ }).check();
  await form.getByRole("button", { name: "Allow access" }).click();
  await page.waitForURL(callback + "**");
  const result = new URL(page.url()).searchParams;
  expect(result.get("iss")).toBe(issuer);
  expect(result.get("state")).toBe("opaque");
  expect(result.has("code") && !result.has("access_token")).toBeTruthy();
  await page.goto("/#assistant");
  await expect(form.getByLabel("Email")).toHaveCount(0);
  await expect(form.getByText(/Waiting for your assistant/)).toBeVisible();
  await form.getByRole("button", { name: "Revoke access" }).click();
  await expect(
    form.getByRole("button", { name: "Create connection" }),
  ).toBeVisible();
  await page.goto("/#connect?client_id=fake");
  await expect(form.getByRole("alert")).toBeVisible();
  await expect(form.getByRole("button", { name: "Allow access" })).toHaveCount(
    0,
  );
  await page.keyboard.press("Escape");
  await expect(form).toHaveCount(0);
});

test("owner sees rolling allowance and overnight purchasing hours before sharing", async ({
  page,
}) => {
  test.skip(
    !!process.env.APP_URL &&
      !/^http:\/\/(localhost|127\.0\.0\.1):/.test(process.env.APP_URL),
    "Local isolated accounts only",
  );
  await page.addInitScript({ content: axe.source });
  await page.goto("/#assistant");
  const form = page.getByRole("dialog");
  await form.getByText("Create account").first().click();
  await form.getByLabel("Email").fill("hours-" + Date.now() + "@example.org");
  await form.getByLabel("Password").fill("local-only-" + Date.now());
  await form.getByLabel("Address").fill("Demo street");
  await form.getByRole("button", { name: "Register" }).click();
  await form.getByLabel("Per day").fill("450");
  await form.getByLabel("Also limit any 24 hours").check();
  await form.getByLabel("Set ordering hours").check();
  await form.getByLabel("From (IST)").fill("22:00");
  await form.getByLabel("Until (IST)").fill("22:00");
  await expect(form.getByText("Choose two different times.")).toBeVisible();
  await form.getByRole("button", { name: "Create connection" }).click();
  await expect(form.getByLabel("One-time token")).toHaveCount(0);
  await form.getByLabel("Until (IST)").fill("02:00");
  await expect(form.getByText("Ends the next day.")).toBeVisible();
  expect(await form.evaluate((e) => e.scrollWidth <= e.clientWidth + 1)).toBe(
    true,
  );
  expect(
    await page.evaluate(async () =>
      (
        await window.axe.run("dialog[open]", {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => v.id),
    ),
  ).toEqual([]);
  await form.getByRole("button", { name: "Create connection" }).click();
  await expect(form.getByText(/₹450 left across 24 hours/)).toBeVisible();
  await expect(form.getByText(/22:00 to 02:00 IST/)).toBeVisible();
  await form.getByRole("button", { name: "Revoke access" }).click();
  await expect(form.getByLabel("One-time token")).toHaveCount(0);
});
