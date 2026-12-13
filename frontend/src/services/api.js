const API_BASE = '/api';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      message = body.detail ?? body.message ?? message;
      if (Array.isArray(message)) {
        message = message.map((item) => item.msg ?? String(item)).join('. ');
      }
    } catch {
      // Keep the useful HTTP status when the response is not JSON.
    }
    throw new Error(String(message));
  }
  if (response.status === 204) return null;
  return response;
}

async function jsonRequest(path, method = 'GET', body) {
  const options = { method, headers: {} };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  const response = await request(path, options);
  return response.json();
}

const projectPath = (projectId) => `/projects/${encodeURIComponent(projectId)}`;

export const api = {
  listProjects(status) {
    const query = status ? `?status=${encodeURIComponent(status)}` : '';
    return jsonRequest(`/projects${query}`);
  },
  createProject(payload) {
    return jsonRequest('/projects', 'POST', payload);
  },
  getProject(projectId) {
    return jsonRequest(projectPath(projectId));
  },
  deleteProject(projectId) {
    return jsonRequest(projectPath(projectId), 'DELETE');
  },
  uploadFile(projectId, role, file) {
    const body = new FormData();
    body.append('role', role);
    body.append('file', file);
    return request(`${projectPath(projectId)}/files`, { method: 'POST', body }).then((response) => response.json());
  },
  analyseTemplate(projectId) {
    return jsonRequest(`${projectPath(projectId)}/template/analyse`, 'POST');
  },
  getTemplateProfile(projectId) {
    return jsonRequest(`${projectPath(projectId)}/template-profile`);
  },
  correctPattern(projectId, patternId, corrected_label) {
    return jsonRequest(`${projectPath(projectId)}/patterns/${encodeURIComponent(patternId)}`, 'PATCH', { corrected_label });
  },
  getContentUnits(projectId, filters = {}) {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') params.set(key, String(value));
    });
    const query = params.toString();
    return jsonRequest(`${projectPath(projectId)}/content-units${query ? `?${query}` : ''}`);
  },
  getConflicts(projectId, status) {
    const query = status ? `?status=${encodeURIComponent(status)}` : '';
    return jsonRequest(`${projectPath(projectId)}/conflicts${query}`);
  },
  resolveConflict(projectId, conflictId, payload) {
    return jsonRequest(`${projectPath(projectId)}/conflicts/${encodeURIComponent(conflictId)}/resolve`, 'POST', payload);
  },
  getOutline(projectId) {
    return jsonRequest(`${projectPath(projectId)}/outline`);
  },
  saveOutline(projectId, slides) {
    return jsonRequest(`${projectPath(projectId)}/outline`, 'PUT', { slides });
  },
  approveOutline(projectId) {
    return jsonRequest(`${projectPath(projectId)}/outline/approve`, 'POST');
  },
  setSlideLayout(projectId, stableSlideId, layoutId) {
    return jsonRequest(`${projectPath(projectId)}/slides/${encodeURIComponent(stableSlideId)}/layout`, 'PUT', { layout_id: layoutId });
  },
  getRuns(projectId) {
    return jsonRequest(`${projectPath(projectId)}/generation-runs`);
  },
  startGeneration(projectId, planId) {
    return jsonRequest(`${projectPath(projectId)}/generation-runs`, 'POST', { plan_id: planId });
  },
  regenerateSlides(projectId, runId, stableSlideIds) {
    return jsonRequest(`${projectPath(projectId)}/generation-runs/${encodeURIComponent(runId)}/regenerate`, 'POST', { stable_slide_ids: stableSlideIds });
  },
  getRun(projectId, runId) {
    return jsonRequest(`${projectPath(projectId)}/generation-runs/${encodeURIComponent(runId)}`);
  },
  downloadArtifact(projectId, artifactId) {
    return request(`${projectPath(projectId)}/outputs/${encodeURIComponent(artifactId)}/download`).then((response) => response.blob());
  }
};