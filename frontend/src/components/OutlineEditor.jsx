import React, { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api.js';

function newSlide(position) {
  return { stable_slide_id: globalThis.crypto?.randomUUID ? globalThis.crypto.randomUUID() : `slide-${Date.now()}-${position}`, position, title: '', key_message: '', supporting_points: [], evidence_content_unit_ids: [], visual_type: null, proposed_pattern_id: null };
}

export default function OutlineEditor({ projectId }) {
  const [outline, setOutline] = useState(null);
  const [slides, setSlides] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [saving, setSaving] = useState(false);
  const [layouts, setLayouts] = useState([]);
  const load = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const current = await api.getOutline(projectId);
      setOutline(current);
      setSlides(Array.isArray(current?.slides) ? current.slides.map((slide) => ({ ...slide, supporting_points: slide.supporting_points ?? [], evidence_content_unit_ids: slide.evidence_content_unit_ids ?? [], visual_type: slide.visual_type ?? '', proposed_pattern_id: slide.proposed_pattern_id ?? '' })) : []);
    } catch (err) {
      if (err.message?.toLowerCase().includes('outline not found')) { setOutline(null); setSlides([]); }
      else setError(err.message || 'Outline could not be loaded.');
    }
    try { const profile = await api.getTemplateProfile(projectId); setLayouts(Array.isArray(profile?.layouts) ? profile.layouts : []); } catch { setLayouts([]); }
    finally { setLoading(false); }
  }, [projectId]);
  useEffect(() => { load(); }, [load]);
  const updateSlide = (slideId, field, value) => setSlides((previous) => previous.map((slide) => slide.stable_slide_id === slideId ? { ...slide, [field]: value } : slide));
  const handleSlideField = (event, slideId) => updateSlide(slideId, event.target.name, event.target.value);
  const addSlide = () => setSlides((previous) => [...previous, newSlide(previous.length + 1)]);
  const removeSlide = (slideId) => setSlides((previous) => previous.filter((slide) => slide.stable_slide_id !== slideId).map((slide, index) => ({ ...slide, position: index + 1 })));
  const moveSlide = (index, direction) => setSlides((previous) => {
    const target = index + direction;
    if (target < 0 || target >= previous.length) return previous;
    const next = [...previous];
    [next[index], next[target]] = [next[target], next[index]];
    return next.map((slide, order) => ({ ...slide, position: order + 1 }));
  });
  const save = async () => {
    setError(''); setMessage('');
    const normalized = slides.map((slide, index) => ({ ...slide, position: index + 1, title: slide.title.trim(), key_message: slide.key_message.trim(), supporting_points: Array.isArray(slide.supporting_points) ? slide.supporting_points : [], evidence_content_unit_ids: Array.isArray(slide.evidence_content_unit_ids) ? slide.evidence_content_unit_ids : [], visual_type: slide.visual_type || null, proposed_pattern_id: slide.proposed_pattern_id || null }));
    if (normalized.some((slide) => !slide.title)) { setError('Every outline slide needs a title.'); return; }
    setSaving(true);
    try { const saved = await api.saveOutline(projectId, normalized); setOutline(saved); setSlides(saved.slides ?? normalized); setMessage('Outline saved as a draft.'); }
    catch (err) { setError(err.message || 'Outline could not be saved.'); }
    finally { setSaving(false); }
  };
  const approve = async () => {
    setError(''); setMessage('');
    if (!outline?.id || !slides.length) { setError('Save an outline with at least one slide before approval.'); return; }
    setSaving(true);
    try { const approved = await api.approveOutline(projectId); setOutline(approved); setMessage('Outline approved. Generation can now use this saved plan.'); }
    catch (err) { setError(err.message || 'Outline could not be approved.'); }
    finally { setSaving(false); }
  };
  const saveLayout = async (slide, layoutId) => {
    if (!layoutId) return;
    setError('');
    try { await api.setSlideLayout(projectId, slide.stable_slide_id, layoutId); setMessage('Slide layout override saved.'); await load(); }
    catch (err) { setError(err.message || 'Layout override could not be saved.'); }
  };
  if (loading) return <section className="panel"><h2>Outline</h2><p role="status">Loading outline…</p></section>;
  return <section className="workflow-panel"><div className="section-heading"><div><h2>Presentation outline</h2><p>Use source evidence to support each slide; unsupported details require user input.</p></div><button className="button button-secondary" type="button" onClick={addSlide}>Add slide</button></div>
    {error && <p className="state-error" role="alert">{error}</p>}{message && <p className="state-success" role="status">{message}</p>}
    {outline?.status === 'approved' && <p className="status-banner">This outline is approved. Editing and saving creates a new draft version.</p>}
    {!slides.length && <div className="empty-state"><p>No saved slides yet. Add a slide to begin an outline.</p></div>}
    <div className="stack-list">{slides.map((slide, index) => <article className="panel outline-slide" key={slide.stable_slide_id} data-testid="outline-slide"><div className="slide-order"><strong>Slide {index + 1}</strong><div><button className="icon-button" type="button" aria-label={`Move slide ${index + 1} up`} disabled={index === 0} onClick={() => moveSlide(index, -1)}>↑</button><button className="icon-button" type="button" aria-label={`Move slide ${index + 1} down`} disabled={index === slides.length - 1} onClick={() => moveSlide(index, 1)}>↓</button><button className="icon-button icon-danger" type="button" aria-label={`Remove slide ${index + 1}`} onClick={() => removeSlide(slide.stable_slide_id)}>×</button></div></div><div className="form-grid"><label className="field field-wide">Slide title<input className="text-input" name="title" value={slide.title ?? ''} onChange={(event) => handleSlideField(event, slide.stable_slide_id)} maxLength={500} /></label><label className="field field-wide">Key message<textarea className="text-input textarea" name="key_message" value={slide.key_message ?? ''} onChange={(event) => handleSlideField(event, slide.stable_slide_id)} maxLength={5000} /></label><label className="field">Visual type<input className="text-input" name="visual_type" value={slide.visual_type ?? ''} onChange={(event) => handleSlideField(event, slide.stable_slide_id)} maxLength={100} /></label><label className="field">Evidence content unit IDs<input className="text-input" name="evidence_content_unit_ids_text" value={(slide.evidence_content_unit_ids ?? []).join(', ')} onChange={(event) => updateSlide(slide.stable_slide_id, 'evidence_content_unit_ids', event.target.value.split(',').map((item) => item.trim()).filter(Boolean))} aria-label={`Evidence content unit IDs for slide ${index + 1}`} /></label><label className="field field-wide">Supporting points, one per line<textarea className="text-input textarea" value={(slide.supporting_points ?? []).join('\n')} onChange={(event) => updateSlide(slide.stable_slide_id, 'supporting_points', event.target.value.split('\n').filter((item) => item.trim()))} aria-label={`Supporting points for slide ${index + 1}`} /></label></div>{slide.layout_mapping && <p className="mapping-note">Mapped layout: {slide.layout_mapping.layout_id ?? '—'} · {slide.layout_mapping.rationale ?? 'No rationale provided'} · confidence {slide.layout_mapping.confidence == null ? '—' : `${Math.round(slide.layout_mapping.confidence * 100)}%`}</p>}<label className="field">Override template layout<select className="select-input" value={slide.layout_mapping?.layout_id ?? ''} onChange={(event) => saveLayout(slide, event.target.value)}><option value="">Use suggested layout</option>{layouts.map((layout) => <option key={layout.id} value={layout.id}>{layout.name ?? layout.layout_key}</option>)}</select></label></article>)}</div>
    <div className="form-actions"><button className="button button-primary" type="button" onClick={save} disabled={saving}>{saving ? 'Saving…' : 'Save draft'}</button><button className="button button-secondary" type="button" onClick={approve} disabled={saving || !outline?.id || !slides.length}>Approve outline</button></div>
  </section>;
}