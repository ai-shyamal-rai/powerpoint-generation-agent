import React, { useState } from 'react';
import { api } from '../services/api.js';

export default function FileUpload({ projectId, files = [], onUploaded }) {
  const [role, setRole] = useState('source');
  const [file, setFile] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [uploading, setUploading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(''); setSuccess('');
    if (!file) { setError('Choose a file to upload.'); return; }
    const name = file.name.toLowerCase();
    const validExtension = role === 'template' ? name.endsWith('.pptx') : name.endsWith('.pptx') || name.endsWith('.docx');
    if (!validExtension) { setError(role === 'template' ? 'Templates must be .pptx files.' : 'Source files must be .pptx or .docx files.'); return; }
    if (files.some((item) => item.filename?.toLowerCase() === name && item.role === role)) { setError('This file is already registered for this role.'); return; }
    setUploading(true);
    try {
      const registered = await api.uploadFile(projectId, role, file);
      setSuccess(`${registered.filename ?? file.name} uploaded; processing status: ${registered.processing_status ?? 'received'}.`);
      setFile(null);
      event.currentTarget.reset();
      if (onUploaded) await onUploaded();
    } catch (err) { setError(err.message || 'File could not be uploaded.'); }
    finally { setUploading(false); }
  };

  return <section className="panel workflow-panel"><div className="section-heading"><div><h2>Project files</h2><p>Use a PowerPoint template and supported source documents.</p></div></div>
    <form className="inline-form" onSubmit={handleSubmit} data-testid="file-upload-form"><label className="field">File role<select className="select-input" value={role} onChange={(event) => setRole(event.target.value)} data-testid="file-role"><option value="template">Template</option><option value="source">Source</option></select></label><label className="field file-picker">Choose file<input className="file-input" type="file" accept={role === 'template' ? '.pptx' : '.pptx,.docx'} onChange={(event) => setFile(event.target.files?.[0] ?? null)} data-testid="file-input" /></label><button className="button button-primary" type="submit" disabled={uploading}>{uploading ? 'Uploading…' : 'Upload file'}</button></form>
    {error && <p className="state-error" role="alert">{error}</p>}{success && <p className="state-success" role="status">{success}</p>}
    <h3 className="subsection-title">Registered files</h3>{files.length === 0 ? <p className="muted">No files uploaded yet.</p> : <div className="table-wrap"><table className="data-table"><thead><tr><th>File</th><th>Role</th><th>Format</th><th>Processing</th><th>Warnings</th></tr></thead><tbody>{files.map((item) => <tr key={item.id} data-testid="file-row"><td>{item.filename ?? '—'}</td><td>{item.role ?? '—'}</td><td>{item.file_format ?? '—'}</td><td>{item.processing_status ?? '—'}</td><td>{Array.isArray(item.warnings) && item.warnings.length ? item.warnings.join('; ') : 'None'}</td></tr>)}</tbody></table></div>}
  </section>;
}