// What the crop model accepts: the lowest and highest values in its training data, rounded inwards.
// The API checks the exact limits again.
export const ranges = {
  nitrogen: [0, 140], phosphorus: [5, 145], potassium: [5, 205],
  temperature: [8.9, 43.6], humidity: [14.3, 99.9], ph: [3.6, 9.9], rainfall: [20.3, 298.5],
};

// Splits a weather reading into values the model can use and values it has never seen.
export function splitReading(reading) {
  const parts = { usable: {}, outside: {} };
  for (const [key, value] of Object.entries(reading)) {
    if (!(key in ranges) || value == null) continue;
    const [low, high] = ranges[key];
    parts[value >= low && value <= high ? 'usable' : 'outside'][key] = value;
  }
  return parts;
}
