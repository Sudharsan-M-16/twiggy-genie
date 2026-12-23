import { test, expect } from "@playwright/test";
import axe from "axe-core";

test("product journey with keyboard, contrast and reflow checks", async ({
  page,
}) => {
  await page.goto("/");
  await page.locator("article").first().waitFor();
  await page.addScriptTag({ content: axe.source });
  async function audit(view: string) {
    const findings = await page.evaluate(async () =>
      (
        await window.axe.run(document, {
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"],
          },
        })
      ).violations.map((v) => [
        v.id,
        v.nodes.length,
        v.nodes[0].target,
        v.nodes[0].failureSummary,
      ]),
    );
    console.log(view, JSON.stringify(findings));
    expect.soft(findings).toEqual([]);
  }
  await audit("menu");
  for (const width of [320, 360, 390, 430, 768, 1024, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 850 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width);
  }
  const signIn = page.getByRole("button", { name: "Sign in" }).first();
  await signIn.focus();
  await page.keyboard.press("Enter");
  await audit("login");
  const dialog = page.locator("dialog");
  await dialog.getByRole("button", { name: "Show characters" }).click();
  await expect(dialog.locator("[name=password]")).toHaveAttribute(
    "type",
    "text",
  );
  await page.keyboard.press("Escape");
  await expect(signIn).toBeFocused();
});
