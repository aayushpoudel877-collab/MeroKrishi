// Fictional wholesale observations for a seven-day practice scenario, in NPR/kg.
const samples = [
  { id: 'tomato', en: 'Tomato', ne: 'गोलभेँडा', prices: [48, 49, 48, 51, 52, 53, 54] },
  { id: 'carrot', en: 'Carrot', ne: 'गाजर', prices: [61, 60, 59, 58, 58, 56, 55] },
  { id: 'cabbage', en: 'Cabbage', ne: 'बन्दाकोबी', prices: [34, 35, 34, 35, 35, 34, 35] },
];

export function buildSampleOutlook() {
  // Fit a least-squares trend on the last seven fictional daily observations.
  const midpoint = 3;
  const round = value => Math.round(value * 10) / 10;
  return samples.map(({ prices, ...commodity }) => {
    const average = prices.reduce((sum, price) => sum + price, 0) / prices.length;
    const slope = prices.reduce((sum, price, index) => sum + (index - midpoint) * price, 0) / 28;
    const last = prices.at(-1);
    const estimate = round(Math.max(0, average + slope * (prices.length + 6 - midpoint)));
    const change = round(estimate - last);
    const direction = Math.abs(change) < 2 ? 'flat' : change > 0 ? 'up' : 'down';
    return { ...commodity, last, estimate, change, direction };
  });
}
