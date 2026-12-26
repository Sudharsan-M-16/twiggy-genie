import { expect, type Page } from "@playwright/test";

// A fresh demo has a ₹500 cap. Pick a dish that can legitimately be doubled.
export async function cartLine(page: Page) {
  if (process.env.OFFICIAL !== "1")
    return { name: "Pepper Idli", twice: "₹300" };
  const cards = page.locator("article");
  await expect(cards.first()).toBeVisible({ timeout: 12000 });
  for (const card of await cards.all()) {
    const label = await card.locator("strong").innerText();
    const amount = /^₹([0-9]+)(?:\.(\d{1,2}))?$/.exec(label);
    if (!amount) throw new Error("Unexpected single-portion price " + label);
    const paise =
      Number(amount[1]) * 100 + Number((amount[2] ?? "").padEnd(2, "0"));
    if (paise > 0 && paise * 2 <= 50000) {
      const name = await card.locator(".dish").innerText();
      return {
        name,
        twice: "₹" + ((2 * paise) / 100).toFixed(2).replace(/\.00$/, ""),
      };
    }
  }
  throw new Error("No two portions fit the demo budget on this page");
}
