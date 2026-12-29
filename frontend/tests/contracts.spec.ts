import { expect, test } from "@playwright/test";

test("keyword reader checks a sample contract end to end", async ({ page }) => {
  const corrections: unknown[] = [];
  await page.route("**/api/correct", (r) => { corrections.push(r.request().postDataJSON()); return r.fulfill({ json: { saved: true } }); });

  await page.goto("/contracts");
  await page.getByRole("combobox", { name: "Client" }).click();
  await page.getByRole("option", { name: "Brightway Janitorial Co" }).click();
  await page.getByRole("button", { name: "Plumbing subcontract" }).click();
  await expect(page.getByRole("combobox", { name: "Client" })).toHaveText("Cedar Ridge Mechanical LLC");
  await page.getByRole("combobox", { name: "Reader" }).click();
  await page.getByRole("option", { name: "Keyword, no key needed" }).click();
  await page.getByRole("button", { name: "Check contract" }).click();

  await expect(page.getByRole("heading", { name: "4 gaps to close before signing" })).toBeFocused();
  await expect(page.getByRole("button", { name: /^Met/ })).toContainText("5");

  const umbrella = page.getByRole("article", { name: "Umbrella/excess, each occurrence" });
  await expect(umbrella).toContainText("Contract asks for $5,000,000. Client has $2,000,000.");
  await umbrella.getByRole("button", { name: "Show in contract" }).click();
  await expect(page.locator("mark")).toContainText("Umbrella liability of $5,000,000 each occurrence");
  await expect(page.locator("mark")).toBeInViewport();

  await expect(page.getByRole("article", { name: "Additional insured, completed operations" })).not.toContainText("Contract asks for");

  await umbrella.getByRole("combobox").click();
  await page.getByRole("option", { name: "Should go to an advisor" }).click();
  await expect(page.getByText("Saved as a test case")).toBeVisible();
  expect(corrections).toMatchObject([{ policy: "cedar", key: "umbrella.each_occurrence", status: "advisor" }]);
  await expect(umbrella).toContainText("Gap");

  await page.getByRole("button", { name: /^Gaps/ }).click();
  await expect(page.getByRole("article")).toHaveCount(4);
  await expect(page.getByText("Subject: Change request for Cedar Ridge Mechanical LLC")).toBeVisible();

  await page.getByRole("combobox", { name: "Client" }).click();
  await page.getByRole("option", { name: "Northlight Data Consulting Inc" }).click();
  await expect(page.getByRole("heading", { name: /gaps to close/ })).toHaveCount(0);
  await expect(page.getByLabel("Or paste the contract text")).toHaveValue(/EXHIBIT C/);
});

test("shows the server's error, and a plain one for a bad length", async ({ page }) => {
  await page.goto("/contracts");
  await page.getByLabel("Or paste the contract text").fill("too short");
  await page.getByRole("button", { name: "Check contract" }).click();
  await expect(page.getByRole("alert")).toHaveText("The contract text is too short or too long.");
  await page.route("**/api/review", (r) => r.fulfill({ status: 400, json: { detail: "Groq's rate limit was reached. Wait a minute and try again." } }));
  await page.getByRole("button", { name: "Check contract" }).click();
  await expect(page.getByRole("alert")).toHaveText("Groq's rate limit was reached. Wait a minute and try again.");
});

for (const path of ["/contracts", "/policies", "/applications", "/apply"])
  test(`${path} fits a 390px screen and says it is unofficial`, async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(path);
    await expect(page.locator("h1")).toBeVisible();
    await expect(page.getByText("Unofficial prototype")).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  });
