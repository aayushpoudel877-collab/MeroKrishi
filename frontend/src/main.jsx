import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import Chart from 'chart.js/auto';
import '@fontsource/mukta/400.css';
import '@fontsource/mukta/600.css';
import '@fontsource-variable/inter';
import './style.css';
import { DailyMarket, Predictions, SoilCheck } from './FarmChecks';
import { districts, districtWeather } from './weather';
import { produceName } from './produce';

const fields = [
  ['nitrogen', 'Nitrogen (N)', 'नाइट्रोजन (N)', 90],
  ['phosphorus', 'Phosphorus (P)', 'फस्फोरस (P)', 42],
  ['potassium', 'Potassium (K)', 'पोटासियम (K)', 43],
  ['temperature', 'Temperature (°C)', 'तापक्रम (°C)', 25.5],
  ['humidity', 'Humidity (%)', 'आर्द्रता (%)', 80],
  ['ph', 'Soil pH', 'माटोको pH', 6.5],
  ['rainfall', 'Rainfall, 30 days (mm)', 'वर्षा, ३० दिन (mm)', 200],
];

async function api(path, { token, json, form, signal, method } = {}) {
  const headers = {};
  if (token) headers.Authorization = 'Bearer ' + token;
  if (json) headers['Content-Type'] = 'application/json';
  const response = await fetch('/api/v1' + path, {
    method: method || (json || form ? 'POST' : 'GET'),
    headers, signal, body: json ? JSON.stringify(json) : form,
  });
  if (response.status === 204) return null;
  let body;
  try {
    body = await response.json();
  } catch (failure) {
    if (failure.name === 'AbortError') throw failure;
    throw Object.assign(new Error('The server returned an unreadable response. Please try again.'), {
      status: response.status,
    });
  }
  if (!response.ok) {
    const detail = Array.isArray(body?.detail)
      ? body.detail.map(({ loc, msg }) => loc.at(-1) + ' — ' + msg).join(' · ')
      : body?.detail;
    throw Object.assign(new Error(detail || 'The request could not be completed.'), {
      status: response.status,
    });
  }
  return body;
}

function Status({ busy, error, tr }) {
  return <>
    {busy && <p role="status">{tr('Loading…', 'लोड हुँदैछ…')}</p>}
    {error && <p className="error" role="alert">{error}</p>}
  </>;
}

function Account({ tr, onLogin }) {
  const [register, setRegister] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function submit(event) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    const { email, password } = data;
    setBusy(true);
    setError('');
    try {
      if (register) await api('/auth/register', { json: data });
      const session = await api('/auth/login', { json: { email, password } });
      const user = await api('/auth/me', { token: session.access_token });
      onLogin({ user, ...session });
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  return <section className="panel compact">
    <h2>{register ? tr('Create farmer account', 'किसान खाता खोल्नुहोस्') : tr('Sign in', 'लगइन गर्नुहोस्')}</h2>
    <form onSubmit={submit} className="stack">
      {register && <label>{tr('Full name', 'पूरा नाम')}<input name="full_name" autoComplete="name" required minLength={2} maxLength={120} /></label>}
      <label>{tr('Email', 'इमेल')}<input type="email" name="email" autoComplete="email" required /></label>
      <label>{tr('Password', 'पासवर्ड')}<input type="password" name="password" autoComplete={register ? 'new-password' : 'current-password'} required minLength={register ? 12 : 1} maxLength={128} /></label>
      {register && <small>{tr('At least 12 characters.', 'कम्तीमा १२ अक्षर।')}</small>}
      <button disabled={busy}>{register ? tr('Create account', 'खाता खोल्नुहोस्') : tr('Sign in', 'लगइन गर्नुहोस्')}</button>
    </form>
    <Status {...{ busy, error, tr }} />
    <button type="button" className="secondary" disabled={busy} onClick={() => { setError(''); setRegister(!register); }}>
      {register ? tr('Back to sign in', 'लगइनमा फर्कनुहोस्') : tr('Create an account', 'नयाँ खाता खोल्नुहोस्')}
    </button>
  </section>;
}

// The model's 22 class labels, with readable English and Nepali names.
const cropNames = {
  apple: ['Apple', 'स्याउ'], banana: ['Banana', 'केरा'], blackgram: ['Black gram', 'मास'],
  chickpea: ['Chickpea', 'चना'], coconut: ['Coconut', 'नरिवल'], coffee: ['Coffee', 'कफी'],
  cotton: ['Cotton', 'कपास'], grapes: ['Grapes', 'अंगुर'], jute: ['Jute', 'जुट'],
  kidneybeans: ['Kidney beans', 'राजमा'], lentil: ['Lentil', 'मसुरो'], maize: ['Maize', 'मकै'],
  mango: ['Mango', 'आँप'], mothbeans: ['Moth beans', 'मोठ'], mungbean: ['Mung bean', 'मुङ'],
  muskmelon: ['Muskmelon', 'खरबुजा'], orange: ['Orange', 'सुन्तला'], papaya: ['Papaya', 'मेवा'],
  pigeonpeas: ['Pigeon pea', 'रहर'], pomegranate: ['Pomegranate', 'अनार'], rice: ['Rice', 'धान'],
  watermelon: ['Watermelon', 'तरबुजा'],
};

function Rankings({ item, tr }) {
  return <div className="rankings">
    <ol>{item.recommendations.map(result => <li key={result.crop}>
      <strong>{cropNames[result.crop.toLowerCase()] ? tr(...cropNames[result.crop.toLowerCase()]) : result.crop}</strong><span>{Math.round(result.model_score * 100)}%</span>
    </li>)}</ol>
    <small>{tr('Random Forest model scores. Field suitability requires local validation.', 'यी मोडेलका अंक हुन्। उपयुक्तता स्थानीय रूपमा जाँच गर्नुहोस्।')}</small>
    {item.model_version && <small>{item.model_version}</small>}
  </div>;
}

function Crop({ tr, request }) {
  const [values, setValues] = useState({});

  function updateValues(next) {
    setValues(next);
    setResult(null);
    setError('');
  }
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [weather, setWeather] = useState({});

  async function fillWeather(index) {
    if (index === '') return setWeather({});
    setWeather({ busy: true });
    try {
      const reading = await districtWeather(districts[index]);
      const filled = Object.fromEntries(Object.entries(reading).filter(([key, value]) => key !== 'time' && value != null));
      setValues(current => ({ ...current, ...filled }));
      setResult(null);
      setWeather({ time: reading.time, missing: !('rainfall' in filled) });
    } catch {
      setWeather({ error: true });
    }
  }

  async function submit(event) {
    event.preventDefault();
    const json = Object.fromEntries(fields.map(([key]) => [key, Number(values[key])]));
    setBusy(true);
    setError('');
    setResult(null);
    try {
      setResult(await request('/crop/recommendations', { json }));
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  return <div className="columns">
    <section className="panel">
      <h2>{tr('Soil and weather', 'माटो र मौसम')}</h2>
      <p>{tr('Use N, P and K values on the same scale as the training dataset.', 'तालिम डेटाकै मापनमा N, P र K का मान राख्नुहोस्।')}</p>
      <form className="stack" onSubmit={submit}>
        <label>{tr('District weather', 'जिल्लाको मौसम')}
          <select disabled={busy || weather.busy} defaultValue="" onChange={event => fillWeather(event.target.value)}>
            <option value="">{tr('Choose your district', 'आफ्नो जिल्ला छान्नुहोस्')}</option>
            {districts.map(([en, ne], index) => <option key={en} value={index}>{tr(en, ne)}</option>)}
          </select>
        </label>
        <p className="weather-note" aria-live="polite">
          {weather.busy && tr('Reading today’s weather…', 'आजको मौसम हेर्दै…')}
          {weather.error && tr('Weather could not be loaded. Type the values yourself.', 'मौसम ल्याउन सकिएन। मान आफैं लेख्नुहोस्।')}
          {weather.time && tr(`Temperature and humidity at ${weather.time.slice(11)} today, rainfall over the last 30 days, from Open-Meteo. You can change them.`,
            `आज ${weather.time.slice(11)} को तापक्रम र आर्द्रता, र पछिल्ला ३० दिनको वर्षा (Open-Meteo)। मान बदल्न सकिन्छ।`)}
          {weather.missing && ' ' + tr('Rainfall was not available.', 'वर्षाको तथ्याङ्क उपलब्ध भएन।')}
        </p>
        <div className="fields">{fields.map(([key, en, ne]) => <label key={key}>{tr(en, ne)}
          <input type="number" step="any" required disabled={busy} value={values[key] ?? ''} onChange={event => updateValues({ ...values, [key]: event.target.value })} />
        </label>)}</div>
        <div className="actions">
          <button disabled={busy}>{tr('Recommend crops', 'बाली सिफारिस हेर्नुहोस्')}</button>
          <button type="button" className="secondary" disabled={busy} onClick={() => updateValues(Object.fromEntries(fields.map(([key, , , value]) => [key, value])))}>
            {tr('Fill demo values', 'नमुना मान राख्नुहोस्')}
          </button>
        </div>
      </form>
      <Status {...{ busy, error, tr }} />
    </section>
    <section className="panel">
      <h2>{tr('Crop recommendations', 'बाली सिफारिस')}</h2>
      {result ? <Rankings item={result} tr={tr} /> : <p>{tr('Submit soil and weather values to see your top three crops.', 'तीन उपयुक्त बाली हेर्न माटो र मौसमका मान राख्नुहोस्।')}</p>}
    </section>
  </div>;
}

function History({ tr, request }) {
  const [state, setState] = useState({ busy: true });
  const [offset, setOffset] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    setState({ busy: true });
    request('/history/recommendations?limit=10&offset=' + offset, { signal: controller.signal })
      .then(data => setState({ data }))
      .catch(error => { if (!controller.signal.aborted) setState({ error: error.message }); });
    return () => controller.abort();
  }, [offset, request]);

  return <section className="panel">
    <h2>{tr('Saved recommendations', 'सुरक्षित सिफारिसहरू')}</h2>
    <Status {...state} tr={tr} />
    {state.data?.items.map(item => <article key={item.id} className="history-item">
      <h3>{new Date(item.created_at).toLocaleString()}</h3>
      <p>{fields.map(([key, en, ne]) => tr(en, ne) + ' ' + item.input[key]).join(' · ')}</p>
      <Rankings item={item} tr={tr} />
    </article>)}
    {state.data?.total === 0 && <p>{tr('No recommendations yet.', 'अहिलेसम्म सिफारिस छैन।')}</p>}
    {state.data?.total > 10 && <div className="actions">
      <button disabled={offset === 0} onClick={() => setOffset(offset - 10)}>{tr('Previous', 'अघिल्लो')}</button>
      <button disabled={offset + 10 >= state.data.total} onClick={() => setOffset(offset + 10)}>{tr('Next', 'अर्को')}</button>
    </div>}
  </section>;
}

function PriceChart({ items, label }) {
  const canvas = useRef();
  useEffect(() => {
    const points = [...items].reverse();
    const chart = new Chart(canvas.current, {
      type: 'line',
      data: {
        labels: points.map(point => point.observed_on),
        datasets: [{
          label, data: points.map(point => Number(point.average_price)),
          borderColor: '#216447', backgroundColor: '#216447', pointRadius: points.length === 1 ? 4 : 0,
        }],
      },
      options: {
        maintainAspectRatio: false, animation: false,
        scales: { x: { ticks: { maxTicksLimit: 6 } } },
      },
    });
    return () => chart.destroy();
  }, [items, label]);
  return <div className="chart"><canvas ref={canvas} role="img" aria-label={label} /></div>;
}

function MarketOutlook({ tr, revision }) {
  const [showRecords, setShowRecords] = useState(false);
  return <>
    <DailyMarket api={api} tr={tr} revision={revision} />
    <Predictions api={api} tr={tr} revision={revision} />
    <details className="market-records" onToggle={event => setShowRecords(event.currentTarget.open)}>
      <summary>{tr('Browse recorded Kalimati prices', 'कालीमाटीको वास्तविक मूल्य अभिलेख हेर्नुहोस्')}</summary>
      {showRecords && <Prices tr={tr} revision={revision} />}
    </details>
  </>;
}

function Prices({ tr, revision }) {
  const [options, setOptions] = useState([]);
  const [selected, setSelected] = useState(0);
  const [listError, setListError] = useState('');
  const [listBusy, setListBusy] = useState(true);
  useEffect(() => {
    const controller = new AbortController();
    setListBusy(true);
    setListError('');
    api('/prices/vegetables', { signal: controller.signal })
      .then(data => { setOptions(data.items); setSelected(0); setListBusy(false); })
      .catch(error => {
        if (!controller.signal.aborted) { setListError(error.message); setListBusy(false); }
      });
    return () => controller.abort();
  }, [revision]);

  const item = options[selected];
  return <section className="panel">
    <h2>{tr('Kalimati wholesale prices', 'कालीमाटी थोक मूल्य')}</h2>
    <Status busy={listBusy} error={listError} tr={tr} />
    {!listBusy && !listError && !item && <p>{tr('No price observations have been imported.', 'मूल्य तथ्याङ्क आयात भएको छैन।')}</p>}
    {item && <>
      <label>{tr('Vegetable', 'तरकारी')}
        <select value={selected} onChange={event => setSelected(Number(event.target.value))}>
          {options.map((option, index) => <option key={JSON.stringify(option)} value={index}>{produceName(option.commodity, tr)}{option.grade && ' · ' + option.grade}</option>)}
        </select>
      </label>
      <PriceSeries key={JSON.stringify(item)} item={item} tr={tr} />
    </>}
  </section>;
}

function PriceSeries({ item, tr }) {
  const [history, setHistory] = useState({ busy: true });
  const [forecast, setForecast] = useState({});
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [range, setRange] = useState({ offset: 0, from: '', to: '' });
  const identity = new URLSearchParams({ commodity: item.commodity, grade: item.grade, market: item.market }).toString();

  useEffect(() => {
    const controller = new AbortController();
    setHistory({ busy: true });
    const query = new URLSearchParams(identity);
    query.set('offset', range.offset);
    query.set('limit', '30');
    if (range.from) query.set('start_date', range.from);
    if (range.to) query.set('end_date', range.to);
    api('/prices/history?' + query, { signal: controller.signal })
      .then(data => setHistory({ data }))
      .catch(error => { if (!controller.signal.aborted) setHistory({ error: error.message }); });
    return () => controller.abort();
  }, [identity, range]);

  async function getForecast(historical) {
    setForecast({ busy: true });
    try {
      setForecast({ data: await api('/prices/forecast?' + identity + '&horizon=7&historical=' + historical) });
    } catch (failure) {
      setForecast({ error: failure.message, stale: failure.status === 409 });
    }
  }

  return <>
    <p>{item.first_observed_on} – {item.last_observed_on} · {item.unit}</p>
    <form className="actions aligned" onSubmit={event => {
      event.preventDefault(); setRange({ offset: 0, from, to });
    }}>
      <label>{tr('From', 'देखि')}<input type="date" value={from} max={to || undefined} onChange={event => setFrom(event.target.value)} /></label>
      <label>{tr('To', 'सम्म')}<input type="date" value={to} min={from || undefined} onChange={event => setTo(event.target.value)} /></label>
      <button className="secondary">{tr('Filter dates', 'मिति छान्नुहोस्')}</button>
      {(from || to || range.from || range.to) && <button type="button" className="secondary" onClick={() => {
        setFrom(''); setTo(''); setRange({ offset: 0, from: '', to: '' });
      }}>{tr('Clear dates', 'मिति हटाउनुहोस्')}</button>}
    </form>
    <Status {...history} tr={tr} />
    {history.data?.total === 0 && <p role="status">{tr('No prices were recorded in this date range.', 'यो मितिमा मूल्य अभिलेख छैन।')}</p>}
    {history.data?.total > 0 && <>
      <PriceChart items={history.data.items} label={tr('Observed average (NPR/kg)', 'औसत मूल्य (रु./किलो)')} />
      <details>
        <summary>{tr('Price observations and sources', 'मूल्य तथ्याङ्क र स्रोत')}</summary>
        <div className="table-wrap"><table><thead><tr><th>{tr('Date', 'मिति')}</th><th>{tr('Average (NPR/kg)', 'औसत (रु./किलो)')}</th><th>{tr('Source', 'स्रोत')}</th></tr></thead>
          <tbody>{history.data.items.map(point => <tr key={point.observed_on}><td>{point.observed_on}</td><td>{Number(point.average_price).toFixed(2)}</td><td>{point.source_name}</td></tr>)}</tbody>
        </table></div>
      </details>
      <div className="actions">
        <button className="secondary" disabled={range.offset === 0} onClick={() => setRange({ ...range, offset: range.offset - 30 })}>{tr('Newer', 'नयाँ')}</button>
        <button className="secondary" disabled={range.offset + 30 >= history.data.total} onClick={() => setRange({ ...range, offset: range.offset + 30 })}>{tr('Older', 'पुरानो')}</button>
      </div>
    </>}
    <h3>{tr('Seven-day forecast', 'सात दिनको पूर्वानुमान')}</h3>
    <button disabled={forecast.busy} onClick={() => getForecast(false)}>{tr('Get forecast', 'पूर्वानुमान हेर्नुहोस्')}</button>
    <Status {...forecast} tr={tr} />
    {forecast.stale && <button className="secondary" onClick={() => getForecast(true)}>{tr('Show historical demo', 'ऐतिहासिक नमुना हेर्नुहोस्')}</button>}
    {forecast.data && <div className="forecast">
      <h4>{forecast.data.data_is_current ? tr('Baseline estimates', 'आधारभूत अनुमान') : tr('Historical forecast demonstration', 'ऐतिहासिक पूर्वानुमानको नमुना')}</h4>
      <p>{tr('Last observation', 'अन्तिम अवलोकन')} {forecast.data.forecast_as_of} · {forecast.data.unit}</p>
      <p>{forecast.data.warning}</p>
      <ul>{forecast.data.items.map(point => <li key={point.forecast_date}>{point.forecast_date}<strong>{Number(point.predicted_price_npr_per_kg).toFixed(2)}</strong></li>)}</ul>
    </div>}
  </>;
}

function Admin({ tr, request, onImport }) {
  const [state, setState] = useState({});
  const [evaluation, setEvaluation] = useState({});

  async function loadEvaluation() {
    setEvaluation({ busy: true });
    try {
      setEvaluation({ data: await request('/admin/models/evaluations') });
    } catch (failure) {
      setEvaluation({ error: failure.message });
    }
  }
  async function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    if (!form.get('source_url')) form.delete('source_url');
    setState({ busy: true });
    try {
      setState({ result: await request('/admin/prices/upload', { form }) });
      onImport();
    } catch (failure) { setState({ error: failure.message }); }
  }
  return <section className="panel compact">
    <h2>{tr('Import wholesale prices', 'थोक मूल्य आयात')}</h2>
    <p>{tr('Upload a UTF-8 CSV of verified daily Kalimati prices in NPR/kg. Maximum 10 MiB.', 'कालीमाटीको प्रमाणित दैनिक थोक मूल्य रु./किलोमा UTF-8 CSV राख्नुहोस्। अधिकतम १० MiB।')}</p>
    <p className="code">commodity,date,unit,minimum_npr,maximum_npr,average_npr</p>
    <form className="stack" onSubmit={submit}>
      <label>{tr('CSV file', 'CSV फाइल')}<input name="file" type="file" accept=".csv,text/csv" required /></label>
      <label>{tr('Source name', 'स्रोतको नाम')}<input name="source_name" required minLength={2} maxLength={160} /></label>
      <label>{tr('Source URL', 'स्रोतको लिंक')}<input name="source_url" type="url" maxLength={2000} /></label>
      <button disabled={state.busy}>{tr('Validate and import', 'जाँच र आयात गर्नुहोस्')}</button>
    </form>
    <Status {...state} tr={tr} />
    {state.result && <p role="status">{tr('Imported', 'आयात')} {state.result.rows_inserted} · {tr('Already present', 'पहिल्यै भएको')} {state.result.rows_unchanged}</p>}
    <h3>{tr('Crop model evaluation', 'बाली मोडेल मूल्याङ्कन')}</h3>
    <button type="button" className="secondary" disabled={evaluation.busy} onClick={loadEvaluation}>
      {tr('View evaluation', 'मूल्याङ्कन हेर्नुहोस्')}
    </button>
    <Status {...evaluation} tr={tr} />
    {evaluation.data && <div>
      <p>{evaluation.data.model_version} · {tr('Benchmark test set', 'परीक्षण डेटासेट')}</p>
      <dl>
        <dt>{tr('Random Forest accuracy', 'Random Forest शुद्धता')}</dt>
        <dd>{(100 * evaluation.data.metrics.random_forest.accuracy).toFixed(2)}%</dd>
        <dt>{tr('Decision Tree accuracy', 'Decision Tree शुद्धता')}</dt>
        <dd>{(100 * evaluation.data.metrics.decision_tree_baseline.accuracy).toFixed(2)}%</dd>
      </dl>
    </div>}
  </section>;
}

const HILLS = 'https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20261118_061438_51052fca-4119-43a0-9abe-f5c9bd1dadb7.mp4';

function Hero({ tr }) {
  // The 11 MB clip only plays on wide screens without data saver or reduced motion; others keep the still.
  const video = useRef();
  const [paused, setPaused] = useState(false);
  const [play] = useState(() => matchMedia('(min-width: 721px) and (prefers-reduced-motion: no-preference)').matches
    && !navigator.connection?.saveData);
  return <section className="hero">
    <div className="word">
      <span aria-hidden="true">KRI</span>
      <span className="window">{play
        ? <>
          <video ref={video} src={HILLS} poster="/hills.webp" autoPlay muted loop playsInline aria-hidden="true" />
          {/* Moving content over five seconds needs a pause control (WCAG 2.2.2). */}
          <button className="pause" aria-label={paused ? tr('Play background video', 'पृष्ठभूमि भिडियो चलाउनुहोस्') : tr('Pause background video', 'पृष्ठभूमि भिडियो रोक्नुहोस्')}
            onClick={() => { paused ? video.current.play() : video.current.pause(); setPaused(!paused); }}>{paused ? '▶' : '❚❚'}</button>
        </>
        : <img src="/hills.webp" alt="" />}</span>
      <span aria-hidden="true">SHI</span>
    </div>
    <h1>{tr('Kalimati market prices, fresh every day', 'कालीमाटीको बजार मूल्य, हरेक दिन ताजा')}</h1>
    <p>{tr('Wholesale prices for about a hundred vegetables and fruits, compared with the previous market day and with our forecast.',
      'करिब सय तरकारी र फलफूलको थोक मूल्य, अघिल्लो बजार दिन र हाम्रो अनुमानसँग तुलना गरेर।')}</p>
  </section>;
}

function App() {
  const [language, setLanguage] = useState('en');
  const [tab, setTab] = useState('prices');
  const [session, setSession] = useState(null);
  const [revision, setRevision] = useState(0);
  const [signOutError, setSignOutError] = useState('');
  const [signingOut, setSigningOut] = useState(false);
  const tr = (en, ne) => language === 'en' ? en : ne;

  useEffect(() => { document.documentElement.lang = language; }, [language]);
  useEffect(() => {
    if (!session) return undefined;
    const timer = setTimeout(() => setSession(current => current === session ? null : current), session.expires_in * 1000);
    return () => clearTimeout(timer);
  }, [session]);

  const request = React.useCallback(async (path, options = {}) => {
    try {
      return await api(path, { ...options, token: session?.access_token });
    } catch (failure) {
      if (failure.status === 401) setSession(current => current === session ? null : current);
      throw failure;
    }
  }, [session]);

  async function signOut() {
    setSigningOut(true);
    setSignOutError('');
    try {
      await request('/auth/logout', { method: 'POST' });
      setSession(null);
      setTab('prices');
    } catch (failure) {
      if (failure.status !== 401) setSignOutError(failure.message);
    } finally {
      setSigningOut(false);
    }
  }

  const tabs = [
    ['prices', 'Market prices', 'बजार मूल्य'],
    ['crop', 'Crop advice', 'बाली सल्लाह'],
    ...(session ? [['soil', 'Soil check', 'माटो जाँच']] : []),
    ['history', 'My history', 'मेरो इतिहास'],
    ...(session?.user.role === 'admin' ? [['admin', 'Administration', 'प्रशासन']] : []),
  ];
  const page = tab === 'admin' && session?.user.role !== 'admin' ? 'prices' : tab;

  return <>
    <a className="skip" href="#main">{tr('Skip to main content', 'मुख्य सामग्रीमा जानुहोस्')}</a>
    <header className="topbar">
      <div className="bar">
        <a className="brand" href="/">MeroKrishi<span lang="ne">मेरो कृषि</span></a>
        <nav className="tabs" aria-label={tr('Main navigation', 'मुख्य नेभिगेसन')}>
          {tabs.map(([key, en, ne]) => <button key={key} className={page === key ? 'tab selected' : 'tab'} aria-current={page === key ? 'page' : undefined} onClick={() => setTab(key)}>{tr(en, ne)}</button>)}
        </nav>
        <div className="actions">
          <button className="quiet" onClick={() => setLanguage(language === 'en' ? 'ne' : 'en')}>{tr('नेपाली', 'English')}</button>
          {session ? <button className="quiet" disabled={signingOut} onClick={signOut} title={session.user.full_name}>{tr('Sign out', 'लगआउट')}</button>
            : <button onClick={() => setTab('account')}>{tr('Sign in', 'लगइन')}</button>}
        </div>
      </div>
    </header>
    <main className="shell" id="main" tabIndex={-1}>
      {signOutError && <p className="error" role="alert">{signOutError}</p>}
      {page === 'prices' ? <Hero tr={tr} /> : <h1 className="page-title">{tr('Farm planning', 'खेती योजना')}</h1>}
      {page === 'prices' && <MarketOutlook tr={tr} language={language} revision={revision} />}
      {(page === 'account' || (!session && ['crop', 'history', 'soil'].includes(page))) &&
        <Account tr={tr} onLogin={next => { setSession(next); if (page === 'account') setTab('crop'); }} />}
      {session && page === 'soil' && <SoilCheck tr={tr} />}
      {session && page === 'crop' && <Crop tr={tr} request={request} />}
      {session && page === 'history' && <History tr={tr} request={request} />}
      {session?.user.role === 'admin' && page === 'admin' && <Admin tr={tr} request={request} onImport={() => setRevision(revision + 1)} />}
    </main>
  </>;
}

createRoot(document.getElementById('root')).render(<App />);
