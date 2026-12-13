import React, { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api.js';

export default function ConflictReview({ projectId }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [resolutionType, setResolutionType] = useState({});
  const [selectedSource, setSelectedSource] = useState({});
  const [correctedValue, setCorrectedValue] = useState({});
  const [savingId, setSavingId] = useState('');
  const [message, setMessage] = useState('');
  const load = useCallback(async () => {
    setLoading(true); setError('');
    try { const result = await api.getConflicts(projectId); setItems(Array.isArray(result?.items) ? result.items : []); }
    catch (err) { setError(err.message || 'Conflicts could not be loaded.'); }
    finally { setLoading(false); }
  }, [projectId]);
  useEffect(() => { load(); }, [load]);
  const updateMap = (setter, id, value) => setter((previous) => ({ ...previous, [id]: value }));
  const handleType = (event, id) => updateMap(setResolutionType, id, event.target.value);
  const handleSource = (event, id) => updateMap(setSelectedSource, id, event.target.value);
  const handleCorrection = (event, id) => updateMap(setCorrectedValue, id, event.target.value);
  const resolve = async (conflict) => {
    const type = resolutionType[conflict.id] ?? 'select_source';
    const payload = { resolution_type: type };
    if (type === 'select_source') {
      const sourceId = selectedSource[conflict.id];
      if (!sourceId) { setError('Select a competing source before saving this resolution.'); return; }
      payload.content_unit_id = sourceId;
    }
    if (type === 'corrected_value') {
      const value = (correctedValue[conflict.id] ?? '').trim();
      if (!value) { setError('Enter a corrected value before saving this resolution.'); return; }
      payload.corrected_value = value;
    }
    setSavingId(conflict.id); setError(''); setMessage('');
    try { await api.resolveConflict(projectId, conflict.id, payload); setMessage('Conflict resolution saved.'); await load(); }
    catch (err) { setError(err.message || 'Conflict resolution could not be saved.'); }
    finally { setSavingId(''); }
  };
  if (loading) return <section className="panel"><h2>Conflict review</h2><p role="status">Loading conflicts…</p></section>;
  return <section className="workflow-panel"><div className="section-heading"><div><h2>Conflict review</h2><p>Competing claims remain unresolved until you explicitly choose or correct one.</p></div></div>
    {error && <p className="state-error" role="alert">{error}</p>}{message && <p className="state-success" role="status">{message}</p>}
    {!items.length && !error && <div className="empty-state"><p>No conflicts are currently recorded.</p></div>}
    <div className="stack-list">{items.map((conflict) => <article className="panel conflict-card" key={conflict.id} data-testid="conflict-row"><div className="section-heading"><div><span className={`status-chip ${conflict.status === 'resolved' ? 'status-resolved' : 'status-warning'}`}>{conflict.status ?? 'Unresolved'}</span><h3>{conflict.claim_summary ?? 'Conflicting claim'}</h3><p>{conflict.conflict_type ?? 'Conflict'}{conflict.resolution_value ? ` · Resolution: ${conflict.resolution_value}` : ''}</p></div></div>
      <ul className="evidence-list">{(conflict.evidence ?? []).map((evidence) => <li key={evidence.content_unit_id}><span>{evidence.claim_text ?? 'Evidence text unavailable'}</span><small>Source unit: {evidence.content_unit_id ?? '—'}</small></li>)}</ul>
      {conflict.status !== 'resolved' && <div className="resolution-controls"><label className="field">Resolution<select className="select-input" value={resolutionType[conflict.id] ?? 'select_source'} onChange={(event) => handleType(event, conflict.id)}><option value="select_source">Select a source</option><option value="corrected_value">Enter a corrected value</option><option value="remove_claim">Remove the claim</option></select></label>{(resolutionType[conflict.id] ?? 'select_source') === 'select_source' && <label className="field">Source to use<select className="select-input" value={selectedSource[conflict.id] ?? ''} onChange={(event) => handleSource(event, conflict.id)}><option value="">Choose evidence</option>{(conflict.evidence ?? []).map((evidence) => <option key={evidence.content_unit_id} value={evidence.content_unit_id}>{evidence.claim_text ?? evidence.content_unit_id}</option>)}</select></label>}{resolutionType[conflict.id] === 'corrected_value' && <label className="field">Corrected value<input className="text-input" value={correctedValue[conflict.id] ?? ''} onChange={(event) => handleCorrection(event, conflict.id)} maxLength={5000} /></label>}<button className="button button-primary" type="button" disabled={savingId === conflict.id} onClick={() => resolve(conflict)}>{savingId === conflict.id ? 'Saving…' : 'Save resolution'}</button></div>}
    </article>)}</div>
  </section>;
}