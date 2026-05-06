import { expect, test } from "@playwright/test";

test("landing page renders the unofficial-implementation banner", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "icec-web" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Read methodology" })).toBeVisible();
});

test("methodology docs are reachable", async ({ page }) => {
  await page.goto("/docs/methodology");
  await expect(page.getByRole("heading", { name: "ICEC v6 methodology" })).toBeVisible();
  await expect(page.getByText("Unofficial summary").first()).toBeVisible();
});
