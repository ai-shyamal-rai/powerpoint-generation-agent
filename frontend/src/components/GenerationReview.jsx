import React, { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api.js';
import ArtifactDownloads from './ArtifactDownloads.jsx';

export default function GenerationReview({ projectId }) {
  const [outline, setOutline] = useState(null);
  const [runs, setRuns] = useState([]);
  const [selectedRunId, setSelectedRunId] = useState('');
  const [runDetail, setRunDetail] = useState(null);
  const [selectedSlides, setSelectedSlides] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const load = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [currentOutline, runList] = await Promise.all([api.getOutline(projectId), api.getRuns(projectId)]);
      setOutline(currentOutline);
      const list = Array.isArray(runList?.items) ? runList.items : [];
      setRuns(list);
      const chosen = selectedRunId && list.some((item) => item.id === selectedRunId) ? selectedRunId : list[0]?.id ?? '';
      setSelectedRunId(chosen);
      if (chosen) setRunDetail(await api.getRun(projectId, chosen));
      else setRunDetail(null);
    } catch (err) { setError(err.message || 'Generation workspace could not be loaded.'); }
    finally { setLoading(false); }
  }, [projectId, selectedRunId]);
  useEffect(() => { load(); }, [load]);
  const handleSelectRun = async (event) => {
    const runId = event.target.value;
    setSelectedRunId(runId); setRunDetail(null); setError('');
    if (!runId) return;
    try { setRunDetail(await api.getRun(projectId, runId)); }
    catch (err) { setError(err.message || 'Run detail could not be loaded.'); }
  };
  const start = async () => {
    setError(''); setMessage('');
    if (outline?.status !== 'approved' || !outline?.id) { setError('Approve the saved outline before starting generation.'); return; }
    setBusy(true);
    try { const run = await api.startGeneration(projectId, outline.id); setMessage(`Generation run ${run.run_number ?? ''} accepted.`); await load(); }
    catch (err) { setError(err.message || 'Generation could not start.'); }
    finally { setBusy(false); }
  };
  const toggleSlide = (event, slideId) => setSelectedSlides((previous) => event.target.checked ? [...new Set([...previous, slideId])] : previous.filter((id) => id !== slideId));
  const regenerate = async () => {
    if (!selectedRunId || !selectedSlides.length) { setError('Select at least one slide to regenerate.'); return; }
    setBusy(true); setError(''); setMessage('');
    try { await api.regenerateSlides(projectId, selectedRunId, selectedSlides); setMessage('Selected slides queued for regeneration.'); setSelectedSlides([]); await load(); }
    catch (err) { setError(err.message || 'Selected slides could not be regenerated.'); }
    finally { setBusy(false); }
  };
  if (loading) return <section className="panel"><h2>Generation</h2><p role="status">Loading generation status…</p></section>;
  const slides = Array.isArray(runDetail?.slides) ? runDetail.slides : [];
  const findings = Array.isArray(runDetail?.findings) ? runDetail.findings : [];
  const artifacts = Array.isArray(runDetail?.artifacts) ? runDetail.artifacts : [];
  return <section className="workflow-panel"><div className="section-heading"><div><h2>Generation and quality review</h2><p>Generation is available only after the current outline has been explicitly approved.</p></div><button className="button button-primary" type="button" onClick={start} disabled={busy || outline?.status !== 'approved'} data-testid="generation-start">{busy ? 'Working…' : 'Start generation'}</button></div>
    {outline?.status !== 'approved' && <p className="status-banner">Generation is blocked until an outline is saved and approved.</p>}{error && <p className="state-error" role="alert">{error}</p>}{message && <p className="state-success" role="status">{message}</p>}
    <section className="panel"><div className="section-heading"><div><h3>Generation runs</h3><p>{runs.length} saved run{runs.length === 1 ? '' : 's'}</p></div><label className="field">Select run<select className="select-input" value={selectedRunId} onChange={handleSelectRun}><option value="">No runs</option>{runs.map((run) => <option key={run.id} value={run.id}>Run {run.run_number ?? '—'} · {run.status ?? 'Unknown'}</option>)}</select></label></div>{!runs.length && <p className="muted">No generation runs yet.</p>}{runDetail && <dl className="detail-list"><div><dt>Status</dt><dd>{runDetail.status ?? '—'}</dd></div><div><dt>Current stage</dt><dd>{runDetail.current_stage ?? '—'}</dd></div><div><dt>Run number</dt><dd>{runDetail.run_number ?? '—'}</dd></div></dl>}</section>
    {runDetail && <><section className="panel"><h3>Slide previews</h3>{!slides.length ? <p className="muted">No generated slides are available for preview.</p> : <div className="stack-list">{slides.map((slide) => <article className="preview-row" key={slide.id}><label className="checkbox-field"><input className="checkbox-input" type="checkbox" checked={selectedSlides.includes(slide.stable_slide_id)} onChange={(event) => toggleSlide(event, slide.stable_slide_id)} />Regenerate slide {slide.slide_number ?? '—'}</label><div><strong>Slide {slide.slide_number ?? '—'}</strong><span className="table-subtext">Stable slide ID: {slide.stable_slide_id ?? '—'}</span>{slide.preview_storage_key && <span className="table-subtext">Preview reference: {slide.preview_storage_key}</span>}</div></article>)}</div>}{slides.length > 0 && <button className="button button-secondary" type="button" disabled={busy || !selectedSlides.length} onClick={regenerate}>Regenerate selected slides</button>}</section>
      <section className="panel"><h3>Quality findings</h3>{!findings.length ? <p className="muted">No quality findings reported.</p> : <ul className="findings-list">{findings.map((finding) => <li key={finding.id}><span className={`severity severity-${String(finding.severity ?? 'info').toLowerCase()}`}>{finding.severity ?? 'Info'}</span><strong>{finding.category ?? 'Finding'}</strong><p>{finding.message ?? 'No details provided.'}</p></li>)}</ul>}</section>
      <ArtifactDownloads projectId={projectId} artifacts={artifacts} />
    </>}
  </section>;
}