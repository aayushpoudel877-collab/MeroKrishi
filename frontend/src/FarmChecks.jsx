import React, { useEffect, useRef, useState } from 'react';

function nepalDay(offset = 0) {
  return new Date(Date.now() + (345 + offset * 1440) * 60000).toISOString().slice(0, 10);
}

export function DailyMarket({ api, tr, revision }) {
  const [choice, choose] = useState('today');
  const [tick, refresh] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const day = choice === 'today' ? nepalDay() : choice === 'yesterday' ? nepalDay(-1) : choice;
  useEffect(() => {
    const timer = setInterval(() => refresh(n => n + 1), 60000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    setError('');
    api('/prices/daily?day=' + day, { signal: controller.signal })
      .then(data => { if (!controller.signal.aborted) setResult(data); })
      .catch(e => { if (!controller.signal.aborted) setError(e.message); });
    return () => controller.abort();
  }, [api, day, tick, revision]);
  const data = result?.day === day ? result : null;
  const fmt = value => value == null ? '—' : Number(value).toLocaleString(undefined, { maximumFractionDigits: 2 });
  return <section className="panel"><h2>{tr('Kalimati daily market', 'कालीमाटी दैनिक बजार')}</h2>
    <div className="actions">{[['today','Today','आज'],['yesterday','Yesterday','हिजो']].map(([key,en,ne]) =>
      <button key={key} aria-pressed={choice === key} className={choice === key ? 'selected' : 'secondary'} onClick={() => choose(key)}>{tr(en,ne)}</button>)}
      <input aria-label={tr('Market date','बजार मिति')} type="date" max={nepalDay()} value={day} onChange={e => e.target.value && choose(e.target.value)} /></div>
    {error && <p role="alert">{error}</p>}
    {!data && !error && <p>{tr('Checking prices…','मूल्य खोज्दै…')}</p>}
    {data && !data.items.length && <p>{tr('No recorded prices for this date.', 'यस मितिको मूल्य उपलब्ध छैन।')} {data.latest && <button onClick={() => choose(data.latest)}>{tr('View latest bulletin','पछिल्लो मूल्य हेर्नुहोस्')} · {data.latest}</button>}</p>}
    {data?.items.length > 0 && <><p>{day} · {tr('Wholesale prices in Rs/kg, sorted by change since yesterday.','थोक मूल्य रु/केजी। हिजोको तुलनामा सबैभन्दा बढी बढेको मूल्य माथि छ।')}</p>
      <p>{tr('Issued forecasts are estimates saved before the market day. The historical baseline uses yesterday’s price after 30 prior observations. A dash means no matching data.', 'जारी अनुमान त्यस दिनअघि सुरक्षित गरिएको अनुमान हो। पुराना ३० मूल्य उपलब्ध भएपछि हिजोको मूल्यलाई आजको आधारभूत अनुमान मानिन्छ। ड्यासले तथ्याङ्क अपुग भएको जनाउँछ।')}</p>
      <div className="table-wrap"><table><thead><tr>{[['Produce','उपज'],['Observed','वास्तविक'],['Change','फरक'],['Issued forecast','जारी अनुमान'],['Issued error','जारी अनुमानको त्रुटि'],['Baseline estimate','आधारभूत अनुमान'],['Baseline error','आधारभूत त्रुटि']].map(([en,ne])=><th key={en}>{tr(en,ne)}</th>)}</tr></thead><tbody>
      {data.items.map(r=><tr key={JSON.stringify([r.commodity,r.grade,r.unit])}><th scope="row">{r.commodity} {r.grade}<small style={{display:'block'}}>{r.source}</small></th><td>{fmt(r.actual)}</td><td>{Number(r.change)>0?'+':''}{fmt(r.change)}</td><td>{fmt(r.issued)}</td><td>{fmt(r.issued_error)}</td><td>{fmt(r.predicted)}</td><td>{fmt(r.error)}</td></tr>)}</tbody></table></div></>}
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
