import React, { useState } from 'react';
import { api } from '../services/api.js';

export default function ArtifactDownloads({ projectId, artifacts = [] }) {
  const [error, setError] = useState('');
  const [downloadingId, setDownloadingId] = useState('');
  const download = async (artifact) => {
    setError(''); setDownloadingId(artifact.id);
    try {
      const blob = await api.downloadArtifact(projectId, artifact.id);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = artifact.filename ?? 'presentation-output';
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (err) { setError(err.message || 'Artifact is not ready to download.'); }
    finally { setDownloadingId(''); }
  };
  return <section className="panel"><h3>Output versions and exports</h3>{error && <p className="state-error" role="alert">{error}</p>}{artifacts.length === 0 ? <p className="muted">No artifacts are available for export.</p> : <div className="table-wrap"><table className="data-table"><thead><tr><th>File</th><th>Type</th><th>Readiness</th><th>Created</th><th>Export</th></tr></thead><tbody>{artifacts.map((artifact) => <tr key={artifact.id} data-testid="artifact-row"><td>{artifact.filename ?? 'Output file'}</td><td>{artifact.artifact_type ?? '—'}</td><td>{artifact.readiness_status ?? 'Unknown'}</td><td>{artifact.created_at ? new Date(artifact.created_at).toLocaleString() : '—'}</td><td><button className="button button-secondary" type="button" disabled={artifact.readiness_status !== 'ready' || downloadingId === artifact.id} onClick={() => download(artifact)} aria-label={`Download ${artifact.filename ?? 'artifact'}`}>{downloadingId === artifact.id ? 'Preparing…' : 'Download'}</button></td></tr>)}</tbody></table></div>}</section>;
}