import React, { useState, useEffect } from 'react';

export default function ProjectGallery({ onSelectProject }) {
  const [projects, setProjects] = useState([]);

  useEffect(() => {
    async function fetchProjects() {
      try {
        const response = await fetch('http://localhost:5000/projects', {
          credentials: 'include'
        });
        const data = await response.json();
        setProjects(data);
      } catch (error) {
        console.error("Error fetching projects:", error);
      }
    }
    fetchProjects();
  }, []);

  return (
    <div>
      <h2>Project Gallery</h2>
      <ul>
        {projects.map((project) => (
          <li key={project.id} onClick={() => onSelectProject(project)}>
            <p>Session ID: {project.session_id}</p>
            <p>Status: {project.status}</p>
            <p>Location: {project.location}</p>
            <p>Date: {project.date}</p>
            <p>Description: {project.description}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
