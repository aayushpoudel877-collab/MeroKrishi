const assert = require('node:assert/strict');
const { mkdir } = require('node:fs/promises');
const { chromium } = require('playwright');

async function main() {
  await mkdir('demo-screenshots', { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    await page.goto('http://127.0.0.1:8000');
    await page.getByRole('heading', { name: 'Kalimati wholesale prices' }).waitFor();
    await page.getByLabel('Vegetable').waitFor();
    await page.locator('canvas').waitFor();
    await page.screenshot({ path: 'demo-screenshots/market-prices.png', fullPage: true });
    await page.getByRole('button', { name: 'Get forecast' }).click();
    await page.getByRole('button', { name: 'Show historical demo' }).click();
    await page.getByRole('heading', { name: 'Historical forecast demonstration' }).waitFor();
    assert.equal(await page.locator('.forecast li').count(), 7);
    await page.screenshot({ path: 'demo-screenshots/historical-forecast.png', fullPage: true });

    await page.getByRole('button', { name: 'Crop advice' }).click();
    await page.getByRole('button', { name: 'Create an account' }).click();
    await page.getByLabel('Full name').fill('Browser Demo Farmer');
    await page.getByLabel('Email').fill('browser-smoke@example.com');
    await page.getByLabel('Password', { exact: true }).fill('browser-smoke-demo-password');
    await page.getByRole('button', { name: 'Create account', exact: true }).click();
    await page.getByRole('button', { name: 'Fill demo values' }).click();
    await page.getByRole('button', { name: 'Recommend crops' }).click();
    await page.locator('.rankings li').nth(2).waitFor();
    assert.equal(await page.locator('.rankings li').count(), 3);
    await page.screenshot({ path: 'demo-screenshots/crop-advice.png', fullPage: true });
    await page.getByRole('button', { name: 'My history' }).click();
    await page.locator('.history-item').waitFor();
    const revoke = page.waitForResponse(response => response.url().endsWith('/auth/logout'));
    await page.getByRole('button', { name: 'Sign out' }).click();
    assert.equal((await revoke).status(), 204);
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByRole('button', { name: 'नेपाली' }).click();
    await page.getByRole('heading', { name: 'खेती योजना' }).waitFor();
    await page.locator('canvas').waitFor();
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
    await page.screenshot({ path: 'demo-screenshots/nepali-mobile.png', fullPage: true });
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
