import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { produceName } from '../src/produce.js';
import { ranges, splitReading } from '../src/ranges.js';
import { districts, districtWeather, readWeather } from '../src/weather.js';

const english = en => en;
const nepali = (en, ne) => ne;

test('rainfall sums finished days and leaves out today', () => {
  const weather = readWeather({ temperature_2m: 21.4, relative_humidity_2m: 70 }, { precipitation_sum: [1.25, null, 2.5, 99] });
  assert.deepEqual(weather, { temperature: 21.4, humidity: 70, rainfall: 3.8 });
});

test('missing weather stays empty so the farmer can type it', () => {
  assert.deepEqual(readWeather(undefined, undefined), { temperature: undefined, humidity: undefined, rainfall: undefined });
});

test('only the district centre is sent, and a failed lookup is reported', async () => {
  const original = globalThis.fetch;
  let asked;
  globalThis.fetch = async url => { asked = new URL(url); return { ok: false, status: 503 }; };
  try {
    await assert.rejects(districtWeather(districts[0]), /weather 503/);
  } finally { globalThis.fetch = original; }
  assert.equal(asked.host, 'api.open-meteo.com');
  assert.deepEqual([asked.searchParams.get('latitude'), asked.searchParams.get('longitude')], ['27.71', '85.32']);
});

test('every district has two names and a point in Nepal', () => {
  assert.equal(districts.length, 24);
  for (const [en, ne, lat, lon] of districts) {
    assert.ok(en && ne && lat > 26.3 && lat < 30.5 && lon > 80 && lon < 88.3, en);
  }
});

test('produce names follow the language, and unknown produce keeps its name', () => {
  assert.equal(produceName('अदुवा', english), 'Ginger');
  assert.equal(produceName('अदुवा', nepali), 'अदुवा');
  assert.equal(produceName('नयाँ उपज', english), 'नयाँ उपज');
});

test('dry-season rain is reported, not sent to a model that never saw it', () => {
  const reading = { temperature: 14.7, humidity: 89, rainfall: 2.3, time: '2026-12-28T20:00' };
  assert.deepEqual(splitReading(reading), { usable: { temperature: 14.7, humidity: 89 }, outside: { rainfall: 2.3 } });
  assert.deepEqual(splitReading({ temperature: undefined, humidity: 50 }), { usable: { humidity: 50 }, outside: {} });
});

test('the form ranges stay just inside the training data', () => {
  const [header, ...rows] = readFileSync(new URL('../../data/raw/crop_recommendation.csv', import.meta.url), 'utf8')
    .trim().split(/\r?\n/).map(line => line.split(','));
  const columns = { nitrogen: 'N', phosphorus: 'P', potassium: 'K' };
  for (const [key, [low, high]] of Object.entries(ranges)) {
    const values = rows.map(row => Number(row[header.indexOf(columns[key] ?? key)]));
    const [min, max] = [Math.min(...values), Math.max(...values)];
    assert.ok(low >= min && low - min <= .1 && high <= max && max - high <= .1, `${key}: ${min} to ${max}`);
  }
});
