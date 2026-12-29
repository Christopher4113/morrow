import { expect, test, type Page } from "@playwright/test";

const steps = (page: Page) => page.getByRole("navigation", { name: "Application steps" });

async function toAddress(page: Page) {
  await page.goto("/apply");
  await page.getByRole("checkbox", { name: "GL", exact: true }).check();
  await steps(page).getByRole("link", { name: "Business address" }).click();
}

async function fill(page: Page, block: string, city: string) {
  const b = page.getByRole("group", { name: block });
  await b.getByLabel("Street address").fill("1 Main St");
  await b.getByLabel("City").fill(city);
  await b.getByLabel("State").fill("TX");
  await b.getByLabel("ZIP code").fill("78701");
}

const next = (page: Page) => page.getByRole("button", { name: "Continue" }).click();
const h1 = (page: Page, name: string) => expect(page.getByRole("heading", { level: 1, name })).toBeVisible();

test.describe("Fix 1: addresses", () => {
  test("both headings are visible", async ({ page }) => {
    await toAddress(page);
    await expect(page.locator("legend", { hasText: "Primary business address" })).toBeInViewport();
    await expect(page.locator("legend")).toHaveCount(1);
    await page.getByLabel("My mailing address is different").check();
    await expect(page.locator("legend", { hasText: "Mailing address" })).toBeVisible();
  });

  test("a complete primary address alone continues", async ({ page }) => {
    await toAddress(page);
    await fill(page, "Primary business address", "Austin");
    await next(page);
    await h1(page, "Organization");
  });

  test("an empty mailing block shows errors only in that block", async ({ page }) => {
    await toAddress(page);
    await fill(page, "Primary business address", "Austin");
    await page.getByLabel("My mailing address is different").check();
    await next(page);
    await expect(page.locator('[id^="mailing."][id$="-error"]')).toHaveCount(4);
    await expect(page.locator('[id^="primary."][id$="-error"]')).toHaveCount(0);
    await expect(page.locator('[id="mailing.street"]')).toBeFocused();
    await expect(page.locator('[id="mailing.street"]')).toHaveAccessibleDescription("Enter a street address.");
  });

  test("the saved draft puts each address under the right key", async ({ page }) => {
    const draft = () => page.evaluate(() => JSON.parse(sessionStorage.getItem("apply.draft")!));
    await toAddress(page);
    await fill(page, "Primary business address", "Austin");
    await page.getByLabel("My mailing address is different").check();
    await fill(page, "Mailing address", "Dallas");
    expect(await draft()).toMatchObject({ products: ["GL"], primary: { city: "Austin" }, mailing: { city: "Dallas" } });
    await page.getByLabel("My mailing address is different").uncheck();
    expect(await draft()).not.toHaveProperty("mailing");
    await page.getByLabel("My mailing address is different").check();
    await expect(page.locator('[id="mailing.city"]')).toHaveValue("Dallas");
  });
});

test.describe("Fix 2: steps", () => {
  test("no step responds with silence", async ({ page }) => {
    await page.goto("/apply");
    for (const name of ["Existing documents", "Business address", "Organization", "Review"]) {
      await page.getByRole("heading", { level: 1 }).focus();
      await steps(page).getByRole("button", { name }).click({ force: true }); // force: Playwright waits on aria-disabled
      await expect(page.getByRole("status").filter({ hasText: "Choose at least one coverage first." })).toBeVisible();
      await expect(page.getByRole("checkbox", { name: "D&O" })).toBeFocused();
    }
    await toAddress(page);
    for (const name of ["Organization", "Review"]) {
      await steps(page).getByRole("button", { name }).click({ force: true }); // force: Playwright waits on aria-disabled
      await expect(page.getByText("Finish your business address first.")).toBeVisible();
      await expect(page.locator('[id="primary.street"]')).toBeFocused();
    }
    await fill(page, "Primary business address", "Austin");
    for (const name of ["Organization", "Review", "Business address", "Existing documents", "Choose products"]) {
      await steps(page).getByRole("link", { name }).click();
      await h1(page, name);
    }
  });

  test("with nothing chosen, Business address shows the message", async ({ page }) => {
    await page.goto("/apply");
    const step = steps(page).getByRole("button", { name: "Business address" });
    await expect(step).toHaveAttribute("aria-disabled", "true");
    await step.click({ force: true });
    await expect(page.getByText("Choose at least one coverage first.")).toBeVisible();
  });

  test("with one coverage chosen, Existing documents opens, and unchoosing locks it again", async ({ page }) => {
    await page.goto("/apply");
    await page.getByRole("checkbox", { name: "Cyber" }).check();
    await steps(page).getByRole("link", { name: "Existing documents" }).click();
    await h1(page, "Existing documents");
    await steps(page).getByRole("link", { name: "Choose products" }).click();
    await page.getByRole("checkbox", { name: "Cyber" }).uncheck();
    await expect(steps(page).getByRole("button", { name: "Existing documents" })).toBeVisible();
  });

  test("it all works by keyboard", async ({ page }) => {
    await page.goto("/apply");
    const locked = steps(page).getByRole("button", { name: "Business address" });
    for (let i = 0; i < 10 && !(await locked.evaluate((e) => e === document.activeElement)); i++) await page.keyboard.press("Tab");
    await expect(locked).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.getByText("Choose at least one coverage first.")).toBeVisible();
    await expect(page.getByRole("checkbox", { name: "D&O" })).toBeFocused();
    await page.keyboard.press("Space");
    const open = steps(page).getByRole("link", { name: "Existing documents" });
    for (let i = 0; i < 10 && !(await open.evaluate((e) => e === document.activeElement)); i++) await page.keyboard.press("Shift+Tab");
    await page.keyboard.press("Enter");
    await h1(page, "Existing documents");
  });
});

test.describe("Fix 3: Back to portal", () => {
  test("shows from Applications, in a new tab, and after a reload", async ({ page, context }) => {
    const back = (p: Page) => p.getByRole("link", { name: "Back to portal" });
    await page.goto("/applications");
    await page.getByRole("link", { name: "Continue" }).click();
    await expect(back(page)).toBeVisible();
    await page.reload();
    await expect(back(page)).toBeVisible();
    const tab = await context.newPage();
    await tab.goto("/apply");
    await back(tab).click();
    await expect(tab).toHaveURL(/\/applications$/);
  });

  test("is hidden when signed out", async ({ page }) => {
    await page.route("**/src/lib/session.ts*", (r) =>
      r.fulfill({ contentType: "text/javascript", body: "export const useSession = () => ({ signedIn: false });" }));
    await page.goto("/apply");
    await h1(page, "Choose products");
    await expect(page.getByText("Back to portal")).toHaveCount(0);
  });
});
