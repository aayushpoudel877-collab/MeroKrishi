import React, { useEffect, useRef, useState } from 'react';
import Chart from 'chart.js/auto';
import { produceName } from './produce';

function nepalDay(offset = 0) {
  return new Date(Date.now() + (345 + offset * 1440) * 60000).toISOString().slice(0, 10);
}

export function DailyMarket({ api, tr, revision }) {
  const [choice, choose] = useState('today');
  const [tick, refresh] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [checkedAt, setCheckedAt] = useState(null);
  const day = choice === 'today' ? nepalDay() : choice === 'yesterday' ? nepalDay(-1) : choice;
  useEffect(() => {
    const timer = setInterval(() => refresh(n => n + 1), 60000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    setError('');
    const load = when => api('/prices/daily?day=' + when, { signal: controller.signal });
    // Before today's bulletin is published, Today shows the latest market day instead of an empty table.
    load(day)
      .then(data => choice === 'today' && !data.items.length && data.latest ? load(data.latest) : data)
      .then(data => { if (!controller.signal.aborted) { setResult({ ...data, requested: day }); setCheckedAt(new Date()); } })
      .catch(e => { if (!controller.signal.aborted) setError(e.message); });
    return () => controller.abort();
  }, [api, choice, day, tick, revision]);
  const data = result?.requested === day ? result : null;
  const moved = data?.items.filter(r => r.change != null && Number(r.change) !== 0) ?? [];
  const rise = moved.reduce((top, r) => !top || Number(r.change) > Number(top.change) ? r : top, null);
  const fall = moved.reduce((top, r) => !top || Number(r.change) < Number(top.change) ? r : top, null);
  const hasIssued = data?.items.some(r => r.issued != null);
  const hasMl = data?.items.some(r => r.ml != null);
  const columns = [['Produce','उपज'],['Observed','वास्तविक'],['Change','फरक'],
    ...(hasMl ? [['ML prediction','ML अनुमान'],['ML error','ML त्रुटि']] : []),
    ...(hasIssued ? [['Issued forecast','जारी अनुमान'],['Issued error','जारी अनुमानको त्रुटि']] : []),
    ['Baseline estimate','आधारभूत अनुमान'],['Baseline error','आधारभूत त्रुटि']];
  const fmt = value => value == null ? '—' : Number(value).toLocaleString(undefined, { maximumFractionDigits: 2 });
  const age = result?.latest && Math.round((Date.parse(nepalDay()) - Date.parse(result.latest)) / 864e5);
  const clock = checkedAt?.toLocaleTimeString(tr('en-GB', 'ne-NP'), { timeZone: 'Asia/Kathmandu', hour: '2-digit', minute: '2-digit' });
  return <section className="panel market"><h2>{tr('Kalimati daily market', 'कालीमाटी दैनिक बजार')}</h2>
    {result?.latest && <p className="freshness">
      <strong>{age === 0 ? tr('Today’s bulletin is in.', 'आजको मूल्य आइसकेको छ।')
        : age === 1 ? tr('Latest bulletin is from yesterday.', 'पछिल्लो मूल्य हिजोको हो।')
        : tr(`Latest bulletin is ${age} days old (${result.latest}).`, `पछिल्लो मूल्य ${age} दिन पुरानो हो (${result.latest})।`)}</strong>
      {' '}{tr(`Checked at ${clock}. The page updates itself every minute.`, `${clock} मा जाँचियो। पेज हरेक मिनेट आफैं अद्यावधिक हुन्छ।`)}
    </p>}
    <div className="actions">{[['today','Today','आज'],['yesterday','Yesterday','हिजो']].map(([key,en,ne]) =>
      <button key={key} aria-pressed={choice === key} className={choice === key ? 'selected' : 'secondary'} onClick={() => choose(key)}>{tr(en,ne)}</button>)}
      <input aria-label={tr('Market date','बजार मिति')} type="date" max={nepalDay()} value={day} onChange={e => e.target.value && choose(e.target.value)} /></div>
    {error && <p role="alert">{error}</p>}
    {!data && !error && <p>{tr('Checking prices…','मूल्य खोज्दै…')}</p>}
    {data && !data.items.length && <p>{tr('No recorded prices for this date.', 'यस मितिको मूल्य उपलब्ध छैन।')} {data.latest && <button onClick={() => choose(data.latest)}>{tr('View latest bulletin','पछिल्लो मूल्य हेर्नुहोस्')} · {data.latest}</button>}</p>}
    {data?.items.length > 0 && <>{data.day !== day && <p>{tr(`Today’s bulletin is not out yet. Showing ${data.day}, the latest market day.`, `आजको मूल्य अझै आएको छैन। पछिल्लो बजार दिन ${data.day} को मूल्य देखाइएको छ।`)}</p>}
      <div className="movers">
        <div><span>{tr('Items traded', 'कारोबार भएका उपज')}</span><strong>{data.items.length}</strong><small>{data.day}</small></div>
        {rise && Number(rise.change) > 0 && <div><span>{tr('Biggest rise', 'सबैभन्दा बढी बढेको')}</span><strong className="up">+{fmt(rise.change)}</strong><small>{produceName(rise.commodity, tr)}, {tr('now Rs', 'अहिले रु')} {fmt(rise.actual)}/kg</small></div>}
        {fall && Number(fall.change) < 0 && <div><span>{tr('Biggest fall', 'सबैभन्दा बढी घटेको')}</span><strong className="down">{fmt(fall.change)}</strong><small>{produceName(fall.commodity, tr)}, {tr('now Rs', 'अहिले रु')} {fmt(fall.actual)}/kg</small></div>}
      </div>
      <p>{data.day} · {tr('Wholesale prices in Rs/kg, sorted by change since the previous market day.','थोक मूल्य रु/केजी। अघिल्लो बजार दिनको तुलनामा सबैभन्दा बढी बढेको मूल्य माथि छ।')}</p>
      <p>{tr('The baseline estimate is the previous market day’s price.', 'आधारभूत अनुमान अघिल्लो बजार दिनको मूल्य हो।')} {hasIssued
        ? tr('Issued forecasts were saved by the daily job before this market day.', 'जारी अनुमान यो बजार दिनअघि दैनिक कामले सुरक्षित गरेको हो।')
        : tr('No forecast was issued before this day, so that column is hidden. The daily job issues one after each new bulletin.', 'यो दिनअघि अनुमान जारी भएको थिएन, त्यसैले त्यो स्तम्भ लुकाइएको छ। दैनिक कामले हरेक नयाँ मूल्यपछि अनुमान जारी गर्छ।')}</p>
      <div className="table-wrap"><table><thead><tr>{columns.map(([en,ne])=><th key={en}>{tr(en,ne)}</th>)}</tr></thead><tbody>
      {data.items.map(r=><tr key={JSON.stringify([r.commodity,r.grade,r.unit])}><th scope="row">{produceName(r.commodity, tr)} {r.grade}</th><td>{fmt(r.actual)}</td><td><span className={'chip ' + (Number(r.change)>0?'up':Number(r.change)<0?'down':'flat')}>{Number(r.change)>0?'+':''}{fmt(r.change)}</span></td>{hasMl && <><td>{fmt(r.ml)}</td><td>{fmt(r.ml_error)}</td></>}{hasIssued && <><td>{fmt(r.issued)}</td><td>{fmt(r.issued_error)}</td></>}<td>{fmt(r.predicted)}</td><td>{fmt(r.error)}</td></tr>)}</tbody></table></div></>}
  </section>;
}

async function inspectPhoto(file) {
  if (file.size > 12 * 1024 * 1024) return 'invalid';
  const url = URL.createObjectURL(file);
  try {
    const photo = new Image();
    photo.src = url;
    await photo.decode();
    if (Math.min(photo.width, photo.height) < 100) return 'unclear';
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 64;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(photo,0,0,64,64);
    const pixels = ctx.getImageData(0,0,64,64).data;
    let clipped = 0, green = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      const [r,g,b] = pixels.subarray(i,i+3);
      if (Math.max(r,g,b)<35 || Math.min(r,g,b)>230 || pixels[i+3]<128) clipped++;
      if (g>r*1.18 && g>b*1.18) green++;
    }
    if (clipped > 2457) return 'unclear';
    return green > 2048 ? 'covered' : 'field';
  } finally { URL.revokeObjectURL(url); }
}

export function SoilCheck({ tr }) {
  const [photo, setPhoto] = useState('');
  const [test, setTest] = useState('');
  const generation = useRef(0);
  async function read(file) {
    const current = ++generation.current;
    setTest(''); setPhoto(file ? 'reading' : '');
    if (!file) return;
    let result;
    try { result = await inspectPhoto(file); } catch { result = 'invalid'; }
    if (current === generation.current) setPhoto(result);
  }
  const advice = {
    wet: [['Wait before cultivating.','अहिले नजोत्नुहोस्।'],['Keep feet and equipment off wet beds.','भिजेको बारीमा नहिँड्नुहोस् र उपकरण नचलाउनुहोस्।'],['Let excess water drain, then repeat the squeeze test.','पानी तर्केर माटो ओभाएपछि फेरि जाँच्नुहोस्।']],
    dry: [['Moisten the bed before preparation.','बारी तयार गर्नुअघि चिस्यान मिलाउनुहोस्।'],['Water a small patch gently and allow it to soak in.','सानो भागमा बिस्तारै पानी हालेर सोसिन दिनुहोस्।'],['Test again at planting depth before working the rest.','बाँकी बारी जोत्नुअघि रोप्ने गहिराइको माटो फेरि जाँच्नुहोस्।']],
    crumbly: [['This patch appears workable.','यो ठाउँको माटो खनजोत गर्न मिल्ने देखिन्छ।'],['Repeat in several parts of the field.','बारीका अरू ठाउँमा पनि जाँच्नुहोस्।'],['Prepare the bed when those samples also crumble easily.','अरू नमुना पनि सजिलै फुटेपछि ब्याड तयार गर्नुहोस्।']]
  };
  return <section className="panel compact"><h2>{tr('Soil workability check','माटो खनजोत जाँच')}</h2>
    <label>{tr('Choose a close-up photo of bare soil in daylight','उज्यालोमा खिचेको खुला माटोको नजिकको फोटो छान्नुहोस्')}<input type="file" accept="image/*" onChange={e=>read(e.target.files[0])}/></label>
    <p>{tr('Your photo stays on this device. The image check screens for poor exposure and green cover. Take a handful of soil at planting depth to check moisture.','फोटो यही उपकरणमा रहन्छ। फोटोमा उज्यालो र हरियो आवरण जाँचिन्छ। चिस्यान बुझ्न रोप्ने गहिराइबाट एक मुठी माटो लिनुहोस्।')}</p>
    <div aria-live="polite">{photo === 'reading' && tr('Reading photo…','फोटो जाँच्दै…')}
    {photo === 'invalid' && tr('Choose a readable photo up to 12 MB.','१२ एमबीसम्मको खुल्ने फोटो छान्नुहोस्।')}
    {photo === 'unclear' && tr('Retake a clear photo in even daylight.','समान उज्यालोमा स्पष्ट फोटो फेरि खिच्नुहोस्।')}
    {photo === 'covered' && tr('Green cover fills much of the frame. Photograph an exposed patch.','फोटोमा हरियो भाग धेरै छ। खुला माटोको फोटो खिच्नुहोस्।')}</div>
    {photo === 'field' && <label>{tr('Squeeze soil from planting depth. What happens when you tap it?','रोप्ने गहिराइको माटो मुठीमा थिचेर हल्का छुँदा के हुन्छ?')}
      <select value={test} onChange={e=>setTest(e.target.value)}><option value="">{tr('Choose a result','नतिजा छान्नुहोस्')}</option>
      <option value="wet">{tr('Sticky ball that smears','टाँसिने डल्लो बन्छ')}</option><option value="dry">{tr('Dusty and very dry','धुलोजस्तो र धेरै सुक्खा')}</option><option value="crumbly">{tr('Loose ball that crumbles easily','हल्का छुँदा डल्लो फुट्छ')}</option></select></label>}
    {advice[test] && <><h3>{tr(...advice[test][0])}</h3><ol>{advice[test].slice(1).map(step=><li key={step[0]}>{tr(...step)}</li>)}</ol><p>{tr('This checks workability only. Soil pH and nutrient levels require a soil test.','यो खनजोतको प्रारम्भिक जाँच हो। पीएच र पोषक तत्वका लागि माटो परीक्षण गराउनुहोस्।')}</p></>}
  </section>;
}

const modelName = { gbm: ['gradient boosting', 'ग्रेडियन्ट बुस्टिङ'], nn: ['neural network', 'न्यूरल नेटवर्क'] };

export function Predictions({ api, tr, revision }) {
  const [state, setState] = useState({});
  const [pick, setPick] = useState('');
  const [all, setAll] = useState(false);
  const [tick, refresh] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => refresh(n => n + 1), 60000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    api('/prices/predictions' + (pick ? '?commodity=' + encodeURIComponent(pick) : ''), { signal: controller.signal })
      .then(data => {
        if (controller.signal.aborted) return;
        if (!pick && data.items.length) setPick((data.outlook?.week[0] ?? data.items[0]).commodity);
        setState({ data, shown: pick });
      })
      .catch(e => { if (!controller.signal.aborted) setState(current => current.data ? current : { error: e.message }); });
    return () => controller.abort();
  }, [api, pick, tick, revision]);
  const data = state.data;
  const fmt = value => value == null ? '—' : Number(value).toLocaleString(undefined, { maximumFractionDigits: 2 });
  if (!data) return <section className="panel predictions"><h2>{tr('Next market day', 'अर्को बजार दिन')}</h2>
    <p>{state.error || tr('Preparing predictions…', 'अनुमान तयार हुँदैछ…')}</p></section>;
  const acc = data.accuracy;
  const best = modelName[acc.model];
  const week = data.outlook?.week ?? [];
  const rows = all ? week : week.slice(0, 10);
  const last = data.outlook?.accuracy.at(-1);
  return <section className="panel predictions">
    <h2>{tr('Prices over the next seven days', 'आउँदो सात दिनको मूल्य')}</h2>
    {last && <>
    <p>{tr(`Forecast from Kalimati prices up to ${data.outlook.data_through}, updated after every new bulletin. The clearest moves come first. Choose a produce to see each day.`,
      `${data.outlook.data_through} सम्मको कालीमाटी मूल्यबाट गरिएको अनुमान, हरेक नयाँ मूल्यपछि अद्यावधिक हुन्छ। सबैभन्दा स्पष्ट परिवर्तन माथि छ। हरेक दिनको मूल्य हेर्न उपज छान्नुहोस्।`)}</p>
    <div className="movers">
      <div><span>{tr('Real price fell inside the range', 'वास्तविक मूल्य दायराभित्र परेको')}</span><strong>{Math.round(last.inside * 100)}%</strong><small>{tr(`of ${last.n.toLocaleString()} past seven-day forecasts`, `विगतका ${last.n.toLocaleString()} सात दिने अनुमानमध्ये`)}</small></div>
      <div><span>{tr('Average miss after seven days', 'सात दिनपछिको औसत त्रुटि')}</span><strong>Rs {fmt(last.mae)}</strong><small>{tr('per kg, single most likely price', 'प्रति केजी, सबैभन्दा सम्भावित मूल्यको')}</small></div>
      <div><span>{tr('Repeating the last price', 'पछिल्लो मूल्य दोहोर्याउँदा')}</span><strong>Rs {fmt(last.mae_last)}</strong><small>{tr('the simple benchmark to beat', 'जित्नुपर्ने सरल आधार')}</small></div>
    </div>
    <div className="table-wrap"><table><thead><tr>{[['Produce','उपज'],['Latest','पछिल्लो'],['In 7 days','७ दिनपछि'],['Likely range','सम्भावित दायरा'],['Chance of rise','बढ्ने सम्भावना'],['Chance of fall','घट्ने सम्भावना']].map(([en, ne]) => <th key={en}>{tr(en, ne)}</th>)}</tr></thead>
      <tbody>{rows.map(r => <tr key={r.commodity} className={r.commodity === pick ? 'picked' : undefined} onClick={() => setPick(r.commodity)}>
        <th scope="row"><button className="pick" aria-pressed={r.commodity === pick} onClick={() => setPick(r.commodity)}>{produceName(r.commodity, tr)}</button></th><td>{fmt(r.last)}</td><td>{rupees(r.price)}</td>
        <td>{rupees(r.low)}–{rupees(r.high)}</td><td><span className={'chip ' + (r.rise > r.fall ? 'up' : 'flat')}>{Math.round(r.rise * 100)}%</span></td><td><span className={'chip ' + (r.fall > r.rise ? 'down' : 'flat')}>{Math.round(r.fall * 100)}%</span></td></tr>)}</tbody></table></div>
    {week.length > 10 && <button className="secondary" onClick={() => setAll(!all)}>{all ? tr('Show top 10', 'शीर्ष १० मात्र') : tr(`Show all ${week.length}`, `सबै ${week.length} हेर्नुहोस्`)}</button>}
    </>}
    <label>{tr('Produce', 'उपज')}<select value={pick} onChange={e => setPick(e.target.value)}>
      {data.items.map(r => [r.commodity, produceName(r.commodity, tr)]).sort((a, b) => a[1].localeCompare(b[1])).map(([key, label]) => <option key={key} value={key}>{label}</option>)}</select></label>
    {data.outlook && data.series && <Outlook outlook={data.outlook} recent={data.series.filter(p => p.actual != null).slice(-21)} name={produceName(state.shown, tr)} tr={tr} />}
    {data.series && <>
      <h3>{tr('Every day: prediction against the real price', 'हरेक दिन: अनुमान र वास्तविक मूल्य')}</h3>
      <p className="note">{tr(`Next-day predictions, each made by models trained only on earlier days. Over ${acc.days} market days the average miss was Rs ${acc.mae_ml} for ${best[0]}, Rs ${acc.mae_nn} for the neural network and Rs ${acc.mae_baseline} for repeating the last price.`,
        `अर्को दिनको अनुमान, हरेक अनुमान त्यसअघिका दिनबाट मात्र सिकेको मोडेलले गरेको। ${acc.days} बजार दिनमा औसत त्रुटि: ${best[1]} रु ${acc.mae_ml}, न्यूरल नेटवर्क रु ${acc.mae_nn}, पछिल्लो मूल्य दोहोर्याउँदा रु ${acc.mae_baseline}।`)}</p>
      <PredictionChart series={data.series} tr={tr} />
      <details>
        <summary>{tr('Show the numbers', 'अङ्कहरू हेर्नुहोस्')}</summary>
        <div className="table-wrap"><table><thead><tr>{[['Date','मिति'],['Real price','वास्तविक मूल्य'],['ML prediction','ML अनुमान'],['Neural network','न्यूरल नेटवर्क']].map(([en, ne]) => <th key={en}>{tr(en, ne)}</th>)}</tr></thead>
          <tbody>{[...data.series].reverse().slice(0, 30).map(p => <tr key={p.date}><td>{p.date}</td><td>{fmt(p.actual)}</td><td>{fmt(p.predicted)}</td><td>{fmt(p.nn)}</td></tr>)}</tbody></table></div>
      </details>
    </>}
  </section>;
}

const rupees = value => Number(value).toLocaleString(undefined, { maximumFractionDigits: value < 100 ? 1 : 0 });

function Outlook({ outlook, recent, name, tr }) {
  const { item } = outlook;
  if (!item) return <p>{tr(`${name} is not in the latest bulletin (${outlook.data_through}), so it has no seven-day forecast.`,
    `${name} पछिल्लो मूल्य सूची (${outlook.data_through}) मा छैन, त्यसैले सात दिनको अनुमान छैन।`)}</p>;
  const percent = value => Math.round(value * 100);
  const weekday = day => new Date(day + 'T00:00Z').toLocaleDateString(tr('en-GB', 'ne-NP'), { timeZone: 'UTC', weekday: 'short', day: 'numeric', month: 'short' });
  return <div className="outlook">
    <h3>{tr(`${name}: next seven days`, `${name}: आउँदो सात दिन`)}</h3>
    <p>{tr(`Rs ${rupees(item.last)}/kg on ${outlook.data_through}. Within a week there is a ${percent(item.rise)}% chance it rises and a ${percent(item.fall)}% chance it falls by more than 2%.`,
      `${outlook.data_through} मा रु ${rupees(item.last)}/केजी। एक हप्तामा २% भन्दा बढी बढ्ने सम्भावना ${percent(item.rise)}% र घट्ने सम्भावना ${percent(item.fall)}% छ।`)}</p>
    <OutlookChart item={item} recent={recent} tr={tr} />
    <ol>{item.days.map(day => <li key={day.date}><span>{weekday(day.date)}</span><strong>Rs {rupees(day.price)}</strong>
      <small>{rupees(day.low)}–{rupees(day.high)}</small></li>)}</ol>
    <p className="note">{tr('The large figure is the most likely price. The small one is the range the price should stay in about eight times out of ten.',
      'ठूलो अङ्क सबैभन्दा सम्भावित मूल्य हो। सानो अङ्क मूल्य दशमध्ये करिब आठ पटक रहने दायरा हो।')}</p>
  </div>;
}

function OutlookChart({ item, recent, tr }) {
  const canvas = useRef();
  useEffect(() => {
    const past = recent.map(p => p.actual);
    const gap = past.slice(1).map(() => null);
    // The forecast starts from the last real price, so the two lines join.
    const ahead = key => [...gap, item.last, ...item.days.map(day => day[key])];
    const line = { pointRadius: 0, borderWidth: 2 };
    const edge = { data: ahead('low'), borderColor: 'transparent', backgroundColor: 'rgba(35, 112, 74, .16)', pointRadius: 0 };
    const chart = new Chart(canvas.current, {
      type: 'line',
      data: {
        labels: [...recent.map(p => p.date), ...item.days.map(day => day.date)],
        datasets: [
          { ...line, label: tr('Real price', 'वास्तविक मूल्य'), data: past, borderColor: '#161816', backgroundColor: '#161816' },
          { ...line, label: tr('Most likely price', 'सबैभन्दा सम्भावित मूल्य'), data: ahead('price'), borderColor: '#23704a', backgroundColor: '#23704a', borderDash: [5, 4] },
          { ...edge, label: tr('Low end', 'तल्लो सीमा') },
          { ...edge, label: tr('Likely range', 'सम्भावित दायरा'), data: ahead('high'), fill: '-1' },
        ],
      },
      options: {
        maintainAspectRatio: false, animation: false, interaction: { mode: 'index', intersect: false },
        scales: { x: { ticks: { maxTicksLimit: 6 }, grid: { display: false } }, y: { title: { display: true, text: 'Rs/kg' } } },
        plugins: { legend: { labels: { usePointStyle: true, boxHeight: 6, filter: entry => entry.datasetIndex !== 2 } } },
      },
    });
    return () => chart.destroy();
  }, [item, recent, tr]);
  return <div className="chart"><canvas ref={canvas} role="img" aria-label={tr('Recent prices and the seven-day forecast range', 'हालको मूल्य र सात दिनको अनुमानित दायरा')} /></div>;
}

function PredictionChart({ series, tr }) {
  const canvas = useRef();
  useEffect(() => {
    const chart = new Chart(canvas.current, {
      type: 'line',
      data: {
        labels: series.map(p => p.date),
        datasets: [
          { label: tr('Real price', 'वास्तविक मूल्य'), data: series.map(p => p.actual), borderColor: '#161816', backgroundColor: '#161816', pointRadius: 0, borderWidth: 2 },
          { label: tr('ML prediction', 'ML अनुमान'), data: series.map(p => p.predicted), borderColor: '#23704a', backgroundColor: '#23704a', borderDash: [5, 4], pointRadius: series.map((p, i) => i === series.length - 1 ? 5 : 0), borderWidth: 2 },
          { label: tr('Neural network', 'न्यूरल नेटवर्क'), data: series.map(p => p.nn), borderColor: '#8a7650', backgroundColor: '#8a7650', pointRadius: 0, borderWidth: 1.5, hidden: true },
        ],
      },
      options: {
        maintainAspectRatio: false, animation: false, interaction: { mode: 'index', intersect: false },
        scales: { x: { ticks: { maxTicksLimit: 6 }, grid: { display: false } }, y: { title: { display: true, text: 'Rs/kg' } } },
        plugins: { legend: { labels: { usePointStyle: true, boxHeight: 6 } } },
      },
    });
    return () => chart.destroy();
  }, [series, tr]);
  return <div className="chart"><canvas ref={canvas} role="img" aria-label={tr('Real prices and daily predictions', 'वास्तविक मूल्य र दैनिक अनुमान')} /></div>;
}
