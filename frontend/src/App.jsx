import React, { useEffect, useMemo, useState } from 'react';

const api = async (path, opts = {}) => {
  const res = await fetch(`http://127.0.0.1:8000/api${path}`, {
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts,
  });
  if (!res.ok) throw new Error((await res.json()).detail || 'Request failed');
  return res.json();
};

export default function App() {
  const [settings, setSettings] = useState({ consent_accepted: false, voice: {} });
  const [devices, setDevices] = useState({ inputs: [], outputs: [] });
  const [logs, setLogs] = useState([]);
  const [status, setStatus] = useState({ ai_voice_active: false, mic_level: 0 });
  const [msg, setMsg] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [voices, setVoices] = useState([]);

  const [voice, setVoice] = useState({ voice_id: '', stability: 0.5, similarity_boost: 0.75, style: 0, latency_optimization: 3, output_volume: 1, watermark_enabled: true });
  const [selectedInput, setSelectedInput] = useState('');
  const [selectedOutput, setSelectedOutput] = useState('');

  const load = async () => {
    const [s, d, l] = await Promise.all([api('/settings'), api('/diagnostics'), api('/logs')]);
    setSettings(s); setVoice(s.voice || voice); setDevices(d.devices); setLogs(l.entries || []);
  };

  useEffect(() => { load().catch(e => setMsg(e.message)); const id=setInterval(()=>api('/diagnostics').then(d=>setStatus({ai_voice_active:d.active,mic_level:d.mic_level})).catch(()=>{}),1000); return ()=>clearInterval(id); }, []);

  const aiIndicator = useMemo(() => status.ai_voice_active ? 'AI voice active' : 'AI voice inactive', [status.ai_voice_active]);

  return (
    <div style={{ fontFamily: 'Arial, sans-serif', maxWidth: 980, margin: '0 auto', padding: 20 }}>
      <h1>Consented Voice Transformation Live-Call App</h1>
      <div style={{ background: status.ai_voice_active ? '#fef08a' : '#e5e7eb', padding: 10, borderRadius: 8, marginBottom: 8 }}><strong>{aiIndicator}</strong> • Mic level: {(status.mic_level * 100).toFixed(0)}%</div>
      {msg && <div style={{ color: 'crimson' }}>{msg}</div>}

      <section><h2>Consent & Legal Use</h2>
        <p>Only voices owned by you or with explicit written consent are permitted.</p>
        <button disabled={settings.consent_accepted} onClick={async()=>{await api('/consent/ack',{method:'POST'}); await load();}}>I Confirm Consent</button>
      </section>

      <section><h2>API Settings</h2>
        <input placeholder='ElevenLabs API key' value={apiKey} onChange={e=>setApiKey(e.target.value)} style={{width:'70%'}}/>
        <button onClick={async()=>{await api('/settings/api-key',{method:'POST',body:JSON.stringify({api_key:apiKey})}); setMsg('API key validated.');}}>Validate Key</button>
        <button onClick={async()=>{const v=await api('/voices'); setVoices(v.voices||[]);}}>Load Voices</button>
        <div>{voices.slice(0,6).map(v=><div key={v.voice_id}>{v.name} ({v.voice_id})</div>)}</div>
      </section>

      <section><h2>Voice Sample Upload</h2>
      <input type='file' accept='.wav,.mp3,.m4a,audio/*' onChange={async(e)=>{const f=e.target.files?.[0]; if(!f) return; const fd=new FormData(); fd.append('file',f); const r=await fetch('http://127.0.0.1:8000/api/voice/upload-sample',{method:'POST',body:fd}); const j=await r.json(); if(!r.ok) throw new Error(j.detail); setMsg(`Uploaded ${j.filename}`);}}/>
      </section>

      <section><h2>Voice Controls</h2>
        <input placeholder='Voice ID' value={voice.voice_id} onChange={e=>setVoice({...voice,voice_id:e.target.value})}/>
        <label>Stability <input type='range' min='0' max='1' step='0.01' value={voice.stability} onChange={e=>setVoice({...voice,stability:+e.target.value})}/></label>
        <label>Similarity <input type='range' min='0' max='1' step='0.01' value={voice.similarity_boost} onChange={e=>setVoice({...voice,similarity_boost:+e.target.value})}/></label>
        <label><input type='checkbox' checked={voice.watermark_enabled} onChange={e=>setVoice({...voice,watermark_enabled:e.target.checked})}/> Enable disclosure/watermark</label>
        <button onClick={async()=>{await api('/voice/settings',{method:'POST',body:JSON.stringify(voice)}); setMsg('Voice settings saved.');}}>Save Voice Settings</button>
      </section>

      <section><h2>Live Call Mode</h2>
      <select value={selectedInput} onChange={e=>setSelectedInput(e.target.value)}><option value=''>Input Device</option>{devices.inputs.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select>
      <select value={selectedOutput} onChange={e=>setSelectedOutput(e.target.value)}><option value=''>Output Device (virtual mic/cable)</option>{devices.outputs.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select>
      <button onClick={async()=>{await api('/audio/devices',{method:'POST',body:JSON.stringify({input_device_id:selectedInput===''?null:+selectedInput,output_device_id:selectedOutput===''?null:+selectedOutput})}); setMsg('Devices saved');}}>Apply Devices</button>
      <button onClick={async()=>{await api('/live-mode',{method:'POST',body:JSON.stringify({enabled:true})});}}>Start Live Voice</button>
      <button onClick={async()=>{await api('/live-mode',{method:'POST',body:JSON.stringify({enabled:false})});}}>Stop</button>
      </section>

      <section><h2>Audio Routing Guide</h2><p>Windows: VB-CABLE. macOS: BlackHole 2ch. Set your call app microphone to the virtual cable output.</p></section>
      <section><h2>Logs / Diagnostics</h2><button onClick={load}>Refresh</button><pre style={{maxHeight:180,overflow:'auto',background:'#111',color:'#0f0',padding:8}}>{JSON.stringify(logs,null,2)}</pre></section>
    </div>
  );
}
