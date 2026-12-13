import React, { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api.js';

export default function ContentInventory({ projectId, files = [] }) {
  const [query, setQuery] = useState('');
  const [fileId, setFileId] = useState('');
  const [result, setResult] = useState({ items: [], total: 0, offset: 0, limit: 25 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const load = useCallback(async (search = query, selectedFile = fileId) => {
    setLoading(true); setError('');
    try { setResult(await api.getContentUnits(projectId, { q: search, file_asset_id: selectedFile, offset: 0, limit: 25 })); }
    catch (err) { setError(err.message || 'Extracted content could not be loaded.'); }
    finally { setLoading(false); }
  }, [projectId, query, fileId]);
  useEffect(() => { load('', ''); }, [projectId]);
  const handleSubmit = (event) => { event.preventDefault(); load(query, fileId); };
  const handleQueryChange = (event) => setQuery(event.target.value);
  const handleFileChange = (event) => setFileId(event.target.value);
  const items = Array.isArray(result?.items) ? result.items : [];
  return <section className="workflow-panel"><div className="section-heading"><div><h2>Source inventory</h2><p>Search extracted claims and inspect their source locations.</p></div></div>
    <form className="inline-form" onSubmit={handleSubmit} data-testid="content-search-form"><label className="field">Search text<input className="text-input" value={query} onChange={handleQueryChange} maxLength={500} data-testid="content-search" /></label><label className="field">Source file<select className="select-input" value={fileId} onChange={handleFileChange} data-testid="content-file-filter"><option value="">All files</option>{files.map((file) => <option key={file.id} value={file.id}>{file.filename ?? file.id}</option>)}</select></label><button className="button button-primary" type="submit" disabled={loading}>Search</button></form>
    {loading && <p role="status" className="state-message">Loading extracted content…</p>}{error && <div className="state-error" role="alert">{error} <button className="button button-secondary" type="button" onClick={() => load(query, fileId)}>Try again</button></div>}
    {!loading && !error && items.length === 0 && <div className="empty-state"><p>No extracted content matches these filters.</p></div>}
    {!loading && !error && items.length > 0 && <><p className="result-count">{result.total ?? items.length} content units</p><div className="inventory-list">{items.map((unit) => <article className="inventory-item" key={unit.id} data-testid="content-row"><div className="inventory-meta"><span className="status-chip">{unit.unit_type ?? 'Content'}</span><span>{formatLocation(unit.source_location)}</span></div><p>{unit.text_content ?? 'No text extracted.'}</p><div className="inventory-meta"><span>Extraction confidence: {unit.extraction_confidence == null ? '—' : `${Math.round(unit.extraction_confidence * 100)}%`}</span><span>Source: {unit.file_asset_id ?? '—'}</span></div></article>)}</div></>}
  </section>;
}

function formatLocation(location) {
  if (!location || typeof location !== 'object') return 'Location unavailable';
  const parts = Object.entries(location).filter(([, value]) => value != null && value !== '').map(([key, value]) => `${key.replaceAll('_', ' ')} ${String(value)}`);
  return parts.length ? parts.join(' · ') : 'Location unavailable';
}