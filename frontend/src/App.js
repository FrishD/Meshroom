import React, { useState } from 'react';
import './App.css';
import ModelViewer from './components/ModelViewer';
import ProjectGallery from './components/ProjectGallery';

function App() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState(null);
  const [location, setLocation] = useState('');
  const [date, setDate] = useState('');
  const [description, setDescription] = useState('');
  const [selectedProject, setSelectedProject] = useState(null);

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('http://localhost:5000/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
        credentials: 'include'
      });
      const data = await response.json();
      setMessage(data.message);
      if (response.ok) {
        setIsLoggedIn(true);
      }
    } catch (error) {
      setMessage('An error occurred. Please try again later.');
    }
  };

  const handleLogout = async () => {
    try {
      const response = await fetch('http://localhost:5000/logout', {
        method: 'POST',
        credentials: 'include'
      });
      const data = await response.json();
      setMessage(data.message);
      setIsLoggedIn(false);
    } catch (error) {
      setMessage('An error occurred. Please try again later.');
    }
  };

  const handleFileChange = (e) => {
    setSelectedFiles(e.target.files);
  };

  const handleUpload = async () => {
    if (!selectedFiles) {
      setMessage('Please select files to upload.');
      return;
    }

    const formData = new FormData();
    for (let i = 0; i < selectedFiles.length; i++) {
      formData.append('images', selectedFiles[i]);
    }
    formData.append('location', location);
    formData.append('date', date);
    formData.append('description', description);


    try {
      const response = await fetch('http://localhost:5000/upload', {
        method: 'POST',
        body: formData,
        credentials: 'include'
      });
      const data = await response.json();
      setMessage(data.message);
    } catch (error) {
      setMessage('An error occurred during file upload.');
    }
  };

  const handleSelectProject = (project) => {
    setSelectedProject(project);
  };


  return (
    <div className="App">
      <header className="App-header">
        {!isLoggedIn ? (
          <div>
            <h1>Login</h1>
            <form onSubmit={handleLogin}>
              <div>
                <label htmlFor="username">Username:</label>
                <input
                  id="username"
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="password">Password:</label>
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
              <button type="submit">Login</button>
            </form>
          </div>
        ) : (
          <div>
            <button onClick={handleLogout}>Logout</button>
            <h1>Upload Images for 3D Model</h1>
            <input type="file" multiple onChange={handleFileChange} />
            <div>
              <label htmlFor="location">Location:</label>
              <input id="location" type="text" value={location} onChange={(e) => setLocation(e.target.value)} />
            </div>
            <div>
              <label htmlFor="date">Date:</label>
              <input id="date" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
            </div>
            <div>
              <label htmlFor="description">Description:</label>
              <textarea id="description" value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>
            <button onClick={handleUpload}>Upload</button>
            <ProjectGallery onSelectProject={handleSelectProject} />
            {selectedProject && <ModelViewer project={selectedProject} />}
          </div>
        )}
        {message && <p>{message}</p>}
      </header>
    </div>
  );
}

export default App;
