import { test, expect } from "@playwright/test";
if (process.env.OFFICIAL === "1" && process.env.TEST_MODEL === "1") {
  test("alternatives are explicit and require a separate choice", async ({
    page,
  }) => {
    await page.goto("/");
    const box = page.getByLabel("Message Genie");
    await expect(box).toBeEditable({ timeout: 15000 });
    await box.fill("Find truffle pasta under 400 without peanuts");
    await box.press("Enter");
    await expect(
      page.getByRole("heading", { name: "Alternatives" }),
    ).toBeVisible({ timeout: 45000 });
    await expect(page.getByTestId("preview")).toHaveCount(0);
    await page.locator("article button[aria-label^='Add ']").first().click();
    await expect(page.getByTestId("preview")).toContainText("peanut", {
      timeout: 12000,
    });
    await page.getByRole("button", { name: "Not now" }).click();
    await expect(page.getByTestId("tracking")).toHaveCount(0);
  });
}

test("voice failures preserve the draft and transcription cannot submit consent", async ({
  page,
}) => {
  await page.addInitScript(() => {
    let attempt = 0;
    class Recognition {
      onerror!: () => void;
      onresult!: (event: { results: { transcript: string }[][] }) => void;
      start() {
        if (++attempt === 1) this.onerror();
        else this.onresult({ results: [[{ transcript: "yes" }]] });
      }
      abort() {}
    }
    Object.defineProperty(window, "webkitSpeechRecognition", {
      value: Recognition,
    });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        cancel() {},
        speak(utterance: SpeechSynthesisUtterance) {
          utterance.dispatchEvent(new Event("error"));
        },
      },
    });
  });
  await page.goto("/");
  const box = page.getByLabel("Message Genie");
  await expect(box).toBeEditable({ timeout: 15000 });
  const mic = page.getByRole("button", { name: "Dictate message" });
  await box.fill("saved draft");
  await mic.click();
  await expect(page.getByText(/Voice input unavailable/)).toBeVisible();
  await expect(box).toHaveValue("saved draft");
  const posts: string[] = [];
  page.on("request", (request) => {
    if (request.url().endsWith("/api/chat") && request.method() === "POST")
      posts.push(request.method());
  });
  await mic.click();
  await expect(box).toHaveValue("yes");
  await expect(box).toBeFocused();
  expect(posts).toHaveLength(0);
  await box.fill("no");
  await box.press("Enter");
  await page.getByRole("button", { name: "Read reply" }).last().click();
  await expect(page.getByText(/Voice playback unavailable/)).toBeVisible();
  await expect(page.getByTestId("tracking")).toHaveCount(0);
});
