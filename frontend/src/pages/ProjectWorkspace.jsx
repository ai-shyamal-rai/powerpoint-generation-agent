import React, { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api.js';
import FileUpload from '../components/FileUpload.jsx';
import TemplateReview from '../components/TemplateReview.jsx';
import ContentInventory from '../components/ContentInventory.jsx';
import ConflictReview from '../components/ConflictReview.jsx';
import OutlineEditor from '../components/OutlineEditor.jsx';
import GenerationReview from '../components/GenerationReview.jsx';

const sections = ['Overview', 'Files', 'Template', 'Content', 'Conflicts', 'Outline', 'Generation'];

export default function ProjectWorkspace() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [detail, setDetail] = useState(null);
  const [active, setActive] = useState('Overview');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const loadProject = useCallback(async () => {
    setLoading(true);
    setError('');
    try { setDetail(await api.getProject(projectId)); }
    catch (err) { setError(err.message || 'Project could not be loaded.'); }
    finally { setLoading(false); }
  }, [projectId]);

  useEffect(() => { loadProject(); }, [loadProject]);

  const handleDelete = async () => {
    if (!window.confirm('Schedule this project for deletion?')) return;
    setMessage('');
    try {
      const result = await api.deleteProject(projectId);
      setMessage(result.message || 'Project deletion scheduled.');
      await loadProject();
    } catch (err) { setMessage(err.message || 'Deletion could not be scheduled.'); }
  };

  if (loading) return <section className="page-section"><h1 className="page-title">Project workspace</h1><p role="status">Loading project…</p></section>;
  if (error) return <section className="page-section"><h1 className="page-title">Project workspace</h1><p className="state-error" role="alert">{error}</p><button className="button button-secondary" type="button" onClick={loadProject}>Try again</button><Link className="text-link back-link" to="/">Back to projects</Link></section>;

  const project = detail?.project;
  const files = Array.isArray(detail?.files) ? detail.files : [];
  const outputs = Array.isArray(detail?.output_versions) ? detail.output_versions : [];

  return <section className="page-section">
    <div className="breadcrumb-row"><Link className="text-link" to="/">Projects</Link><span aria-hidden="true">/</span><span>{project?.name ?? 'Project'}</span></div>
    <div className="page-heading"><div><p className="eyebrow">PROJECT WORKSPACE</p><h1 className="page-title">Project workspace</h1><p className="page-intro">{project?.name ?? 'Untitled project'} <span className="status-chip">{project?.status ?? 'Unknown'}</span></p></div><button className="button button-secondary" type="button" onClick={handleDelete} data-testid="project-delete">Schedule deletion</button></div>
    {message && <p className="state-message" role="status">{message}</p>}
    <nav className="workspace-nav" aria-label="Project workflow">{sections.map((section) => <button key={section} type="button" className={`workspace-tab${active === section ? ' is-active' : ''}`} aria-current={active === section ? 'page' : undefined} onClick={() => setActive(section)}>{section}</button>)}</nav>
    {active === 'Overview' && <div className="workspace-grid"><section className="panel"><h2>Project status</h2><dl className="detail-list"><div><dt>Status</dt><dd>{project?.status ?? '—'}</dd></div><div><dt>Last updated</dt><dd>{project?.updated_at ? new Date(project.updated_at).toLocaleString() : '—'}</dd></div><div><dt>Description</dt><dd>{project?.description || 'No description provided.'}</dd></div></dl></section><section className="panel"><h2>Output versions</h2>{outputs.length === 0 ? <p className="muted">No output versions are available yet.</p> : <ul className="plain-list">{outputs.map((output) => <li key={output.id}><span>{output.filename ?? output.artifact_type ?? 'Output'}</span><span className="status-chip">{output.readiness_status ?? 'Unknown'}</span></li>)}</ul>}</section><section className="panel"><h2>Project files</h2>{files.length === 0 ? <p className="muted">No files uploaded.</p> : <ul className="plain-list">{files.map((file) => <li key={file.id}><span>{file.filename}</span><span className="status-chip">{file.processing_status ?? 'Unknown'}</span></li>)}</ul>}</section></div>}
    {active === 'Files' && <FileUpload projectId={projectId} files={files} onUploaded={loadProject} />}
    {active === 'Template' && <TemplateReview projectId={projectId} />}
    {active === 'Content' && <ContentInventory projectId={projectId} files={files} />}
    {active === 'Conflicts' && <ConflictReview projectId={projectId} />}
    {active === 'Outline' && <OutlineEditor projectId={projectId} />}
    {active === 'Generation' && <GenerationReview projectId={projectId} />}
    <button className="visually-hidden" type="button" onClick={() => navigate('/')}>Return to projects</button>
  </section>;
}