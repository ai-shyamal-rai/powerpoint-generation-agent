import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../services/api.js';
import ProjectForm from '../components/ProjectForm.jsx';

function readableDate(value) {
  if (!value) return '—';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleString();
}

export default function ProjectList() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);

  const loadProjects = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const result = await api.listProjects();
      setProjects(Array.isArray(result?.items) ? result.items : []);
    } catch (err) {
      setError(err.message || 'Projects could not be loaded.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadProjects(); }, [loadProjects]);

  const handleCreated = (project) => {
    setProjects((previous) => [project, ...previous.filter((item) => item.id !== project.id)]);
    setShowForm(false);
  };

  return (
    <section className="page-section">
      <div className="page-heading">
        <div><p className="eyebrow">WORKSPACE</p><h1 className="page-title">Projects</h1><p className="page-intro">Set up presentations, review evidence, and track generated versions.</p></div>
        <button className="button button-primary" type="button" onClick={() => setShowForm((value) => !value)} data-testid="project-create-open">{showForm ? 'Close form' : 'New project'}</button>
      </div>
      {showForm && <ProjectForm onCreated={handleCreated} onCancel={() => setShowForm(false)} />}
      {loading && <p className="state-message" role="status">Loading projects…</p>}
      {!loading && error && <div className="state-message state-error" role="alert"><span>{error}</span><button className="button button-secondary" type="button" onClick={loadProjects}>Try again</button></div>}
      {!loading && !error && projects.length === 0 && <div className="empty-state"><h2>No projects yet</h2><p>Create a project to begin a presentation workflow.</p><button className="button button-primary" type="button" onClick={() => setShowForm(true)}>Create a project</button></div>}
      {!loading && !error && projects.length > 0 && <div className="table-wrap"><table className="data-table"><thead><tr><th>Project</th><th>Status</th><th>Last updated</th><th>Outputs</th><th><span className="visually-hidden">Open project</span></th></tr></thead><tbody>{projects.map((project) => <tr key={project.id} data-testid="project-row"><td><Link className="table-link" to={`/projects/${project.id}`}>{project.name ?? 'Untitled project'}</Link><span className="table-subtext">{project.description || 'No description'}</span></td><td><span className="status-chip">{project.status ?? 'Unknown'}</span></td><td>{readableDate(project.updated_at)}</td><td>Open project for versions</td><td><Link className="text-link" to={`/projects/${project.id}`}>Open</Link></td></tr>)}</tbody></table></div>}
    </section>
  );
}