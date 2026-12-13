import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { api } from './services/api.js';
import ProjectList from './pages/ProjectList.jsx';

vi.mock('./services/api.js', () => ({ api: { listProjects: vi.fn(), createProject: vi.fn() } }));

afterEach(async () => { cleanup(); vi.clearAllMocks(); });

describe('project list acceptance journey', () => {
  it('displays the backend project name and workflow status', async () => {
    vi.mocked(api.listProjects).mockResolvedValue({ items: [{ id: 'p-42', name: 'Board pack', description: 'Monthly leadership update', status: 'template_uploaded', updated_at: '2025-02-14T08:30:00Z' }], total: 1 });
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><ProjectList /></MemoryRouter>);
    expect(await screen.findByRole('heading', { name: 'Projects' })).toBeInTheDocument();
    expect(await screen.findByRole('link', { name: 'Board pack' })).toBeInTheDocument();
    expect(await screen.findByText('template_uploaded')).toBeInTheDocument();
  });
});