import React, { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api.js';

export default function TemplateReview({ projectId }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [labels, setLabels] = useState({});
  const [savingId, setSavingId] = useState('');
  const load = useCallback(async () => {
    setLoading(true); setError('');
    try { setProfile(await api.getTemplateProfile(projectId)); }
    catch (err) { setError(err.message || 'Template profile is not available yet.'); }
    finally { setLoading(false); }
  }, [projectId]);
  useEffect(() => { load(); }, [load]);
  const handleAnalyse = async () => {
    setMessage(''); setError('');
    try { const result = await api.analyseTemplate(projectId); setMessage(result.message ?? 'Template analysis accepted.'); await load(); }
    catch (err) { setError(err.message || 'Template analysis could not start.'); }
  };
  const handleLabelChange = (event) => {
    const { name, value } = event.target;
    setLabels((previous) => ({ ...previous, [name]: value }));
  };
  const saveLabel = async (pattern) => {
    const corrected_label = (labels[pattern.id] ?? pattern.corrected_label ?? pattern.detected_label ?? '').trim();
    if (!corrected_label) { setError('Pattern label cannot be empty.'); return; }
    setSavingId(pattern.id); setError(''); setMessage('');
    try { await api.correctPattern(projectId, pattern.id, corrected_label); setMessage('Pattern label saved.'); await load(); }
    catch (err) { setError(err.message || 'Pattern label could not be saved.'); }
    finally { setSavingId(''); }
  };
  if (loading) return <section className="panel"><h2>Template profile</h2><p role="status">Loading template profile…</p></section>;
  return <section className="workflow-panel"><div className="section-heading"><div><h2>Template review</h2><p>The supplied template defines the presentation’s visual structure.</p></div><button className="button button-primary" type="button" onClick={handleAnalyse}>Analyse template</button></div>
    {error && <p className="state-error" role="alert">{error}</p>}{message && <p className="state-success" role="status">{message}</p>}
    {!profile && <div className="empty-state"><p>No template profile is available. Upload a .pptx template and start analysis.</p></div>}
    {profile && <><section className="panel"><h3>Profile summary</h3><dl className="detail-list"><div><dt>Analysis status</dt><dd>{profile.analysis_status ?? '—'}</dd></div><div><dt>Slide size</dt><dd>{profile.slide_width == null || profile.slide_height == null ? '—' : `${profile.slide_width} × ${profile.slide_height}`}</dd></div><div><dt>Layouts</dt><dd>{Array.isArray(profile.layouts) ? profile.layouts.length : 0}</dd></div><div><dt>Patterns</dt><dd>{Array.isArray(profile.patterns) ? profile.patterns.length : 0}</dd></div></dl><h4 className="subsection-title">Theme metadata</h4><KeyValueList value={profile.theme_metadata} /></section>
      <section className="panel"><h3>Layouts</h3>{!profile.layouts?.length ? <p className="muted">No layouts detected.</p> : <div className="table-wrap"><table className="data-table"><thead><tr><th>Layout</th><th>Key</th><th>Placeholders</th><th>Reference slide</th></tr></thead><tbody>{profile.layouts.map((layout) => <tr key={layout.id}><td>{layout.name ?? '—'}</td><td>{layout.layout_key ?? '—'}</td><td>{Array.isArray(layout.placeholder_data) ? layout.placeholder_data.length : 0}</td><td>{layout.reference_slide_id ?? '—'}</td></tr>)}</tbody></table></div>}</section>
      <section className="panel"><h3>Detected patterns</h3>{!profile.patterns?.length ? <p className="muted">No patterns detected.</p> : <div className="stack-list">{profile.patterns.map((pattern) => <div className="pattern-row" key={pattern.id}><div><strong>{pattern.detected_label ?? 'Unlabelled pattern'}</strong><span className="table-subtext">Confidence: {pattern.confidence == null ? '—' : `${Math.round(pattern.confidence * 100)}%`}</span></div><label className="field">Corrected label<input className="text-input" name={pattern.id} value={labels[pattern.id] ?? pattern.corrected_label ?? pattern.detected_label ?? ''} onChange={handleLabelChange} maxLength={255} data-testid="pattern-label" /></label><button className="button button-secondary" type="button" disabled={savingId === pattern.id} onClick={() => saveLabel(pattern)}>{savingId === pattern.id ? 'Saving…' : 'Save label'}</button></div>)}</div>}</section>
      <section className="panel"><h3>Design constraints</h3><KeyValueList value={profile.design_constraints} /></section></>}
  </section>;
}

function KeyValueList({ value }) {
  const entries = value && typeof value === 'object' ? Object.entries(value) : [];
  if (!entries.length) return <p className="muted">No metadata provided.</p>;
  return <dl className="metadata-list">{entries.map(([key, item]) => <div key={key}><dt>{key.replaceAll('_', ' ')}</dt><dd>{item == null ? '—' : typeof item === 'object' ? `${Array.isArray(item) ? item.length : Object.keys(item).length} entries` : String(item)}</dd></div>)}</dl>;
}