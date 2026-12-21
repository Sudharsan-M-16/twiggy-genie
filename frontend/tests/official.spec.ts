import {test, expect} from "@playwright/test";
if (process.env.OFFICIAL === "1") {
  test("official menu, trace, consent, tracking stream and repeat", async ({page})=>{
    await page.goto("/");
    await expect(page.locator("article").first()).toBeVisible({timeout:12000});
    const button=(name:string)=>page.getByRole("button",{name,exact:true}).first();
    await button("For right now").click();
    await expect(page.getByText("Your matches")).toBeVisible({timeout:15000});
    await page.locator("summary").first().click();
    await expect(page.getByText(/search_restaurants/).first()).toBeVisible();
    const card=page.locator("article").first();
    const total=await card.locator("strong").innerText();
    const dish=await card.locator(".dish").innerText();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    await card.locator('[aria-label^="Add "]').click();
    await expect(page.getByTestId("preview")).toContainText(total,{timeout:12000});
    await expect(page.getByTestId("tracking")).toHaveCount(0);
    const stream=page.waitForResponse(r=>r.url().endsWith("/events") && r.status()===200);
    await button("Yes, place order").click();
    await stream;
    await expect(page.locator(".reached").first()).toHaveText(/placed/i);
    if (await page.getByLabel("Close cart").isVisible()) await page.getByLabel("Close cart").click();
    await button("My usual").click();
    await expect(page.getByText(/From your last order/)).toBeVisible({timeout:12000});
    await expect(page.locator("article .dish").first()).toContainText(dish);
  });
}
