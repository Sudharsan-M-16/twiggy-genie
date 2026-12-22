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
