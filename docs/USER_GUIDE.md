# User guide

Open the site in a phone or computer browser. If you run it yourself, the address is http://127.0.0.1:8000. The **नेपाली / English** button at the top changes the language.

## Without an account

### See today's prices

**Market prices** opens first. The green line says how old the latest bulletin is. The table shows each produce, its price in Rs/kg and the change since the previous market day. Choose **Yesterday** or a date to look back.

![Daily market table](screenshots/daily-market.png)

"We expected" is the forecast made from earlier days only. "How close" compares it with the real price.

### See the next seven days

The next section lists the expected price in seven days, a likely range, and the chance of a rise or a fall of more than 2%. Choose a produce to see each day.

![Seven-day outlook](screenshots/seven-day-outlook.png)

Look at the range as well as the single price. In past forecasts about 8 out of 10 real prices fell inside it. The forecast does not know about strikes, floods or festivals.

### Browse older prices

Open **Browse recorded Kalimati prices**, choose a vegetable, and set the dates.

## With a farmer account

Choose **Sign in**, then **Create an account**. The password needs at least 12 characters. You are signed out after 30 minutes. There is no password reset yet, so keep the password safe.

### Get crop advice

1. Open **Crop advice**.
2. Choose your district to fill in temperature, humidity and the rain of the last 30 days. You can change them.
3. Enter N, P, K and pH from a soil test report. The accepted range is under each box.
4. Choose **Recommend crops**.

![Crop advice](screenshots/crop-advice.png)

In the dry season there is often less rain than the model knows. The page then shows the measured value and leaves the box empty. Enter the rain you expect while the crop grows.

The percentages are model scores. They are not the chance of a good harvest. The model learned from a public dataset, not from Nepali farms, so ask a local adviser before you plant.

### Check whether the soil can be worked

1. Open **Soil check** and choose a clear daylight photo of bare soil. The photo stays on your phone.
2. Squeeze a handful of soil from planting depth and choose what happens.
3. Follow the advice shown.

This does not measure pH or nutrients.

### See earlier advice

**My history** lists your saved recommendations. Other users cannot see them.

## Administrator

An operator gives the administrator role in the database. See [administrator access](DEPLOYMENT.md#administrator-access).

- **Import prices:** open **Administration**, choose a CSV file, name its source, and choose **Validate and import**. If one row is wrong, nothing is imported. The columns are in the [import guide](PRICE_DATA_IMPORT.md).
- **View the crop model evaluation:** choose **View evaluation**.

## If something goes wrong

| Message | What to do |
|---|---|
| Weather could not be loaded | Type the values yourself. |
| Latest bulletin is several days old | The market may be closed or its site may be down. The last prices stay visible. |
| No forecast for the coming days | No bulletin has arrived for a week. The forecast returns with the next one. |
| Incorrect email or password | Check both. After 30 minutes you must sign in again. |
