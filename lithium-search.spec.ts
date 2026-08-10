import { test, expect } from '@playwright/test';

test('search for lithium', async ({ page }) => {
  await page.goto('https://stageshop.livguard.com/');
  await page.click('text="Search"');
  await page.fill('input[placeholder="Search"]', 'lithium');
  await page.press('input[placeholder="Search"]', 'Enter');
  await expect(page).toContainText('Search results for "lithium"');
  const results = page.locator('.product');
  await expect(results).toHaveCount(1, { minimum: 1 });
});
