// District headquarters, approximate. Only this point is sent to Open-Meteo, never the device location.
export const districts = [
  ['Kathmandu', 'काठमाडौं', 27.71, 85.32],
  ['Lalitpur', 'ललितपुर', 27.67, 85.32],
  ['Bhaktapur', 'भक्तपुर', 27.67, 85.43],
  ['Kavrepalanchok', 'काभ्रेपलाञ्चोक', 27.62, 85.55],
  ['Dolakha', 'दोलखा', 27.67, 86.03],
  ['Makwanpur', 'मकवानपुर', 27.43, 85.03],
  ['Chitwan', 'चितवन', 27.68, 84.43],
  ['Dhanusha', 'धनुषा', 26.73, 85.93],
  ['Sarlahi', 'सर्लाही', 26.86, 85.56],
  ['Morang', 'मोरङ', 26.45, 87.27],
  ['Sunsari', 'सुनसरी', 26.61, 87.15],
  ['Jhapa', 'झापा', 26.54, 88.09],
  ['Ilam', 'इलाम', 26.91, 87.93],
  ['Kaski', 'कास्की', 28.21, 83.99],
  ['Syangja', 'स्याङ्जा', 28.09, 83.87],
  ['Palpa', 'पाल्पा', 27.87, 83.55],
  ['Mustang', 'मुस्ताङ', 28.78, 83.73],
  ['Rupandehi', 'रुपन्देही', 27.70, 83.45],
  ['Dang', 'दाङ', 28.04, 82.49],
  ['Banke', 'बाँके', 28.05, 81.62],
  ['Surkhet', 'सुर्खेत', 28.60, 81.62],
  ['Jumla', 'जुम्ला', 29.27, 82.18],
  ['Kailali', 'कैलाली', 28.70, 80.59],
  ['Kanchanpur', 'कञ्चनपुर', 28.96, 80.18],
];

export async function districtWeather([, , lat, lon], signal) {
  const query = new URLSearchParams({
    latitude: lat, longitude: lon, timezone: 'Asia/Kathmandu',
    current: 'temperature_2m,relative_humidity_2m',
    daily: 'precipitation_sum', past_days: 30, forecast_days: 1,
  });
  const response = await fetch('https://api.open-meteo.com/v1/forecast?' + query, { signal });
  if (!response.ok) throw new Error('weather ' + response.status);
  const { current, daily } = await response.json();
  return { ...readWeather(current, daily), time: current.time };
}

// The last daily value is today's forecast, so only the 30 finished days are summed.
export function readWeather(current, daily) {
  const days = (daily?.precipitation_sum ?? []).slice(0, -1).filter(value => value != null);
  return {
    temperature: current?.temperature_2m,
    humidity: current?.relative_humidity_2m,
    rainfall: days.length ? Math.round(days.reduce((sum, value) => sum + value, 0) * 10) / 10 : undefined,
  };
}
