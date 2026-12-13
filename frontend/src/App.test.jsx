import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { api } from './services/api.js';
import ProjectList from './pages/ProjectList.jsx';
import ProjectForm from './components/ProjectForm.jsx';

vi.mock('./services/api.js', () => ({
  api: {
    listProjects: vi.fn(),
    createProject: vi.fn()
  }
}));

afterEach(async () => { cleanup(); vi.clearAllMocks(); });

 describe('project workflow UI', () => {
  beforeEach(async () => { vi.mocked(api.listProjects).mockReset(); vi.mocked(api.createProject).mockReset(); });

  it('renders the Projects heading and a fetched project row', async () => {
    vi.mocked(api.listProjects).mockResolvedValue({ items: [{ id: 'project-1', name: 'Quarterly review', status: 'setup', updated_at: '2025-01-02T12:00:00Z' }], total: 1 });
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><ProjectList /></MemoryRouter>);
    expect(await screen.findByRole('heading', { name: 'Projects' })).toBeInTheDocument();
    expect(await screen.findByRole('link', { name: 'Quarterly review' })).toBeInTheDocument();
  });

  it('shows a useful empty state after an empty project response', async () => {
    vi.mocked(api.listProjects).mockResolvedValue({ items: [], total: 0 });
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><ProjectList /></MemoryRouter>);
    expect(await screen.findByText('No projects yet')).toBeInTheDocument();
  });

  it('rejects a blank project name with a field-specific message', async () => {
    const onCreated = vi.fn();
    render(<ProjectForm onCreated={onCreated} />);
    screen.getByRole('button', { name: 'Create project' }).click();
    expect(await screen.findByRole('alert')).toHaveTextContent('Project name is required.');
    expect(api.createProject).not.toHaveBeenCalled();
  });

  it('shows a recoverable error when project loading fails', async () => {
    vi.mocked(api.listProjects).mockRejectedValue(new Error('Service unavailable'));
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><ProjectList /></MemoryRouter>);
    expect(await screen.findByRole('alert')).toHaveTextContent('Service unavailable');
    expect(await screen.findByRole('button', { name: 'Try again' })).toBeInTheDocument();
  });
});