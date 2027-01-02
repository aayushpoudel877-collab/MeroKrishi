const assert = require('node:assert/strict');
const { mkdir } = require('node:fs/promises');
const { chromium } = require('playwright');

async function main() {
  await mkdir('demo-screenshots', { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const browserErrors = [];
    page.on('pageerror', error => browserErrors.push(error.message));
    // Just before midnight in Nepal. Advance the real polling code without a minute-long sleep.
    await page.clock.install({ time: new Date('2021-05-12T18:14:00Z') });
    await page.clock.pauseAt(new Date('2021-05-12T18:14:30Z'));
    await page.goto('http://127.0.0.1:8000');
    await page.getByRole('heading', { name: 'Kalimati daily market' }).waitFor();
    assert.equal(await page.getByRole('button', { name: 'Soil check' }).count(), 0);
    const marketDate = page.getByLabel('Market date');
    assert.equal(await marketDate.inputValue(), '2021-05-12');
    const refreshed = page.waitForResponse(response => {
      const url = new URL(response.url());
      return url.pathname.endsWith('/prices/daily') && url.searchParams.get('day') === '2021-05-13';
    });
    await page.clock.fastForward(60000);
    assert.equal((await refreshed).status(), 200);
    const today = await marketDate.inputValue();
    assert.equal(today, '2021-05-13');
    await page.clock.resume();
    await page.getByRole('button', { name: 'Yesterday', exact: true }).click();
    assert.ok((await marketDate.inputValue()) < today);
    await page.getByRole('button', { name: 'Today', exact: true }).click();
    assert.equal(await marketDate.inputValue(), today);
    await marketDate.fill('2021-05-12');
    await page.getByRole('columnheader', { name: 'Change' }).waitFor();
    await page.screenshot({ path: 'demo-screenshots/market-prices.png', fullPage: true });
    await page.getByText('Browse recorded Kalimati prices', { exact: true }).click();
    await page.getByRole('heading', { name: 'Kalimati wholesale prices' }).waitFor();
    await page.getByLabel('Vegetable').waitFor();
    await page.locator('.market-records canvas').waitFor();
    await page.getByLabel('To', { exact: true }).fill('1900-01-01');
    await page.getByRole('button', { name: 'Filter dates' }).click();
    await page.getByText('No prices were recorded in this date range.').waitFor();
    await page.getByRole('button', { name: 'Clear dates' }).click();
    await page.locator('.market-records canvas').waitFor();
    await page.locator('.outlook li').first().waitFor();
    assert.equal(await page.locator('.outlook li').count(), 7);
    await page.screenshot({ path: 'demo-screenshots/seven-day-forecast.png', fullPage: true });

    await page.getByRole('button', { name: 'Crop advice' }).click();
    await page.getByRole('button', { name: 'Create an account' }).click();
    await page.getByLabel('Full name').fill('Browser Demo Farmer');
    await page.getByLabel('Email').fill('browser-smoke@example.com');
    await page.getByLabel('Password', { exact: true }).fill('browser-smoke-demo-password');
    await page.getByRole('button', { name: 'Create account', exact: true }).click();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByRole('button', { name: 'Soil check' }).click();
    const upload = page.locator('input[type=file]');
    async function uploadColor(color) {
      const encoded = await page.evaluate(fill => {
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = 200;
        const context = canvas.getContext('2d');
        context.fillStyle = fill;
        context.fillRect(0, 0, 200, 200);
        return canvas.toDataURL('image/png').split(',')[1];
      }, color);
      await upload.setInputFiles({ name: 'field.png', mimeType: 'image/png', buffer: Buffer.from(encoded, 'base64') });
    }
    await uploadColor('#101010');
    await page.getByText('Retake a clear photo in even daylight.').waitFor();
    await uploadColor('#238823');
    await page.getByText('Green cover fills much of the frame.', { exact: false }).waitFor();
    await uploadColor('#80674f');
    for (const [value, name] of [['wet', 'Wait before cultivating.'], ['dry', 'Moisten the bed before preparation.'], ['crumbly', 'This patch appears workable.']]) {
      await page.getByRole('combobox').selectOption(value);
      await page.getByRole('heading', { name, exact: true }).waitFor();
    }
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
    await page.screenshot({ path: 'demo-screenshots/soil-mobile.png', fullPage: true });
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.getByRole('button', { name: 'Crop advice' }).click();
    // In the dry season a district has less rain than the model knows; the form says so and leaves it empty.
    await page.route('https://api.open-meteo.com/**', route => route.fulfill({ json: {
      current: { time: '2021-05-13T00:00', temperature_2m: 15, relative_humidity_2m: 60 },
      daily: { precipitation_sum: [2.3, 0] },
    } }));
    await page.getByLabel('District weather').selectOption({ label: 'Chitwan' });
    await page.getByText('measured 2.3, but the model only knows', { exact: false }).waitFor();
    assert.equal(await page.getByLabel('Rainfall, 30 days (mm)').inputValue(), '');
    assert.equal(await page.getByLabel('Humidity (%)').inputValue(), '60');
    await page.getByRole('button', { name: 'Fill demo values' }).click();
    await page.getByRole('button', { name: 'Recommend crops' }).click();
    await page.locator('.rankings li').nth(2).waitFor();
    assert.equal(await page.locator('.rankings li').count(), 3);
    await page.screenshot({ path: 'demo-screenshots/crop-advice.png', fullPage: true });
    await page.getByLabel('Soil pH', { exact: true }).fill('6.6');
    assert.equal(await page.locator('.rankings li').count(), 0);
    await page.getByRole('button', { name: 'My history' }).click();
    await page.locator('.history-item').waitFor();
    const revoke = page.waitForResponse(response => response.url().endsWith('/auth/logout'));
    await page.getByRole('button', { name: 'Sign out' }).click();
    assert.equal((await revoke).status(), 204);
    await page.getByRole('banner').getByRole('button', { name: 'Sign in' }).click();
    await page.getByLabel('Email').fill('smoke@example.com');
    await page.getByLabel('Password', { exact: true }).fill('smoke-only-passphrase');
    await page.getByRole('main').getByRole('button', { name: 'Sign in', exact: true }).click();
    await page.getByRole('button', { name: 'Administration' }).click();
    await page.getByRole('button', { name: 'View evaluation' }).click();
    await page.getByText('Random Forest accuracy', { exact: true }).waitFor();
    await page.getByLabel('CSV file').setInputFiles({
      name: 'browser-fixture.csv',
      mimeType: 'text/csv',
      buffer: Buffer.from(
        'commodity,date,unit,minimum_npr,maximum_npr,average_npr\nBrowser/Fixture,2020-01-02,kg,10,20,15\n',
      ),
    });
    await page.getByLabel('Source name').fill('Isolated browser test fixture');
    await page.getByRole('button', { name: 'Validate and import' }).click();
    await page.getByRole('status').filter({ hasText: 'Imported 1' }).waitFor();
    await page.getByRole('button', { name: 'Sign out' }).click();
    await page.getByRole('heading', { name: 'Kalimati daily market' }).waitFor();
    await page.getByText('Browse recorded Kalimati prices', { exact: true }).click();
    await page.getByLabel('Vegetable').selectOption({ label: 'Browser/Fixture' });
    await page.locator('.market-records canvas').waitFor();
    await page.getByText('Price observations and sources', { exact: true }).click();
    await page.getByText('Isolated browser test fixture', { exact: true }).waitFor();
    await page.getByText('Browse recorded Kalimati prices', { exact: true }).click();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByRole('button', { name: 'नेपाली' }).click();
    await page.getByRole('heading', { name: 'बजार मूल्य' }).waitFor();
    await page.getByRole('heading', { name: 'कालीमाटी दैनिक बजार' }).waitFor();
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390);
    await page.screenshot({ path: 'demo-screenshots/nepali-mobile.png', fullPage: true });
    assert.deepEqual(browserErrors, [], 'The dashboard raised an uncaught JavaScript error');
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
