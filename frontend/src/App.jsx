import React from 'react';
import { Link, Route, Routes } from 'react-router-dom';
import ProjectList from './pages/ProjectList.jsx';
import ProjectWorkspace from './pages/ProjectWorkspace.jsx';

export default function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <Link className="brand" to="/" aria-label="PowerPoint Generation Agent home">
          <svg className="brand-mark" viewBox="0 0 32 32" role="img" aria-label="">
            <rect x="3" y="4" width="20" height="24" rx="2" fill="none" stroke="currentColor" strokeWidth="2" />
            <path d="M9 11h9M9 16h9M9 21h6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            <path d="m22 12 7 4-7 4z" fill="currentColor" />
          </svg>
          <span>PowerPoint Generation Agent</span>
        </Link>
        <nav className="top-nav" aria-label="Main navigation">
          <Link to="/" className="nav-link">Projects</Link>
        </nav>
      </header>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<ProjectList />} />
          <Route path="/projects/:projectId" element={<ProjectWorkspace />} />
          <Route path="*" element={<ProjectList />} />
        </Routes>
      </main>
    </div>
  );
}