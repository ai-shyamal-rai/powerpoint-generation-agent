import React, { useState } from 'react';
import { api } from '../services/api.js';

const initialForm = { name: '', description: '', purpose: '', audience: '', desired_slide_min: '', desired_slide_max: '', tone: '', language: 'English', presentation_type: '', must_include_topics: '', exclusions: '', appendix_preference: false };

export default function ProjectForm({ onCreated, onCancel }) {
  const [formData, setFormData] = useState(initialForm);
  const [fieldError, setFieldError] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
       ...prev,
       [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    const name = formData.name.trim();
    if (!name) {
      setFieldError('Project name is required.');
      return;
    }
    if (formData.desired_slide_min && formData.desired_slide_max && Number(formData.desired_slide_min) > Number(formData.desired_slide_max)) {
      setFieldError('Minimum slide count must not exceed maximum slide count.');
      return;
    }
    setFieldError('');
    setSaving(true);
    const settings = {
      purpose: formData.purpose || null,
      audience: formData.audience || null,
      desired_slide_min: formData.desired_slide_min ? Number(formData.desired_slide_min) : null,
      desired_slide_max: formData.desired_slide_max ? Number(formData.desired_slide_max) : null,
      tone: formData.tone || null,
      language: formData.language || 'English',
      presentation_type: formData.presentation_type || null,
      must_include_topics: formData.must_include_topics.split('\n').map((value) => value.trim()).filter(Boolean),
      exclusions: formData.exclusions.split('\n').map((value) => value.trim()).filter(Boolean),
      appendix_preference: formData.appendix_preference
    };
    try {
      const project = await api.createProject({ name, description: formData.description || null, settings });
      onCreated(project);
    } catch (err) {
      setError(err.message || 'Project could not be created.');
    } finally {
      setSaving(false);
    }
  };

  return <form className="form-panel" onSubmit={handleSubmit} noValidate data-testid="project-form">
    <div className="section-heading"><div><h2>Project setup</h2><p>Set the brief and presentation preferences.</p></div></div>
    <div className="form-grid">
      <label className="field field-wide">Project name <span className="required-mark">*</span><input className="text-input" name="name" value={formData.name} onChange={handleChange} maxLength={255} aria-invalid={Boolean(fieldError && !formData.name.trim())} aria-describedby={fieldError ? 'project-form-error' : undefined} data-testid="project-name" /></label>
      <label className="field field-wide">Description<textarea className="text-input textarea" name="description" value={formData.description} onChange={handleChange} maxLength={10000} data-testid="project-description" /></label>
      <label className="field">Purpose<input className="text-input" name="purpose" value={formData.purpose} onChange={handleChange} maxLength={5000} /></label>
      <label className="field">Audience<input className="text-input" name="audience" value={formData.audience} onChange={handleChange} maxLength={2000} /></label>
      <label className="field">Minimum slides<input className="text-input" type="number" min="1" max="100" name="desired_slide_min" value={formData.desired_slide_min} onChange={handleChange} /></label>
      <label className="field">Maximum slides<input className="text-input" type="number" min="1" max="100" name="desired_slide_max" value={formData.desired_slide_max} onChange={handleChange} /></label>
      <label className="field">Tone<input className="text-input" name="tone" value={formData.tone} onChange={handleChange} maxLength={100} /></label>
      <label className="field">Language<input className="text-input" name="language" value={formData.language} onChange={handleChange} maxLength={40} /></label>
      <label className="field">Presentation type<input className="text-input" name="presentation_type" value={formData.presentation_type} onChange={handleChange} maxLength={100} /></label>
      <label className="field field-wide">Topics to include <span className="field-hint">One topic per line</span><textarea className="text-input textarea" name="must_include_topics" value={formData.must_include_topics} onChange={handleChange} /></label>
      <label className="field field-wide">Topics to exclude <span className="field-hint">One topic per line</span><textarea className="text-input textarea" name="exclusions" value={formData.exclusions} onChange={handleChange} /></label>
      <label className="checkbox-field field-wide"><input className="checkbox-input" type="checkbox" name="appendix_preference" checked={formData.appendix_preference} onChange={handleChange} /> Include an appendix where useful</label>
    </div>
    {fieldError && <p id="project-form-error" className="field-error" role="alert">{fieldError}</p>}
    {error && <p className="state-error" role="alert">{error}</p>}
    <div className="form-actions"><button className="button button-primary" type="submit" disabled={saving} data-testid="project-save">{saving ? 'Creating…' : 'Create project'}</button>{onCancel && <button className="button button-quiet" type="button" onClick={onCancel}>Cancel</button>}</div>
  </form>;
}