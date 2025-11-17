import React, { useEffect, useState } from 'react';
import styles from './App.module.css';
import Header from './components/Header';
import TaskFilters from './components/TaskFilters';
import Task from './components/Task';
import { ThemeProvider, useTheme } from './context/ThemeContext';

const API_BASE = 'http://127.0.0.1:8000';

function AppContent() {
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState('');
  const [category, setCategory] = useState('');
  const [deadline, setDeadline] = useState('');
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [recognition, setRecognition] = useState(null);
  const [showStoredTasks, setShowStoredTasks] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterPriority, setFilterPriority] = useState('');
  const [showCompleted, setShowCompleted] = useState(true);
  const { darkMode, toggleDarkMode } = useTheme();

  useEffect(() => {
    if (showStoredTasks) fetchTasks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [showStoredTasks, searchTerm, filterCategory, filterPriority, showCompleted]);

  useEffect(() => {
    if (window.webkitSpeechRecognition || window.SpeechRecognition) {
      const SpeechRecognition = window.webkitSpeechRecognition || window.SpeechRecognition;
      const recognitionInstance = new SpeechRecognition();
      recognitionInstance.continuous = true;
      recognitionInstance.interimResults = true;
      
      recognitionInstance.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map(result => result[0])
          .map(result => result.transcript)
          .join('');
        
        if (event.results[0].isFinal) {
          setDescription(prev => prev + ' ' + transcript);
        }
      };

      recognitionInstance.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsRecording(false);
      };

      recognitionInstance.onend = () => {
        setIsRecording(false);
      };

      setRecognition(recognitionInstance);
    }
    
    return () => {
      if (recognition) {
        recognition.stop();
      }
    };
  }, []);

  async function fetchTasks() {
    setLoading(true);
    setError(null);
    try {
      const queryParams = new URLSearchParams();
      if (!showCompleted) queryParams.append('completed', 'false');
      if (filterCategory) queryParams.append('category', filterCategory);
      if (filterPriority) queryParams.append('priority', filterPriority);
      if (searchTerm) queryParams.append('search', searchTerm);

      const url = `${API_BASE}/api/tasks?${queryParams.toString()}`;
      const res = await fetch(url);
      if (!res.ok) throw new Error(`GET /api/tasks failed: ${res.status}`);
      const data = await res.json();
      setTasks(data);
    } catch (e) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }

  async function handleToggleComplete(taskId) {
    try {
      const res = await fetch(`${API_BASE}/api/tasks/${taskId}/toggle-completion`, { method: 'PATCH' });
      if (!res.ok) throw new Error(`Failed to toggle task: ${res.status}`);
      const updated = await res.json();
      setTasks(prev => prev.map(t => (t.id === taskId ? updated : t)));
    } catch (e) {
      setError(e?.message || String(e));
    }
  }

  async function handleDuplicate(taskId) {
    try {
      const res = await fetch(`${API_BASE}/api/tasks/${taskId}/duplicate`, { method: 'POST' });
      if (!res.ok) throw new Error(`Failed to duplicate task: ${res.status}`);
      const newTask = await res.json();
      setTasks(prev => [newTask, ...prev]);
    } catch (e) {
      setError(e?.message || String(e));
    }
  }

  async function handleDelete(taskId) {
    if (!window.confirm('Are you sure you want to delete this task?')) return;
    try {
      const res = await fetch(`${API_BASE}/api/tasks/${taskId}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(`Failed to delete task: ${res.status}`);
      setTasks(prev => prev.filter(t => t.id !== taskId));
    } catch (e) {
      setError(e?.message || String(e));
    }
  }

  function handleEdit(task) {
    setDescription(task.description || '');
    setPriority(task.priority || '');
    setCategory(task.category || '');
    setDeadline(task.deadline || '');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function handleMicClick() {
    if (!recognition) {
      setError('Speech recognition is not supported in your browser');
      return;
    }

    if (isRecording) {
      recognition.stop();
      setIsRecording(false);
    } else {
      recognition.start();
      setIsRecording(true);
      setError(null);
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    const body = { description };
    if (priority) body.priority = priority;
    if (category) body.category = category;
    if (deadline) body.deadline = deadline;

    try {
      const res = await fetch(`${API_BASE}/api/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `POST failed: ${res.status}`);
      }
      const created = await res.json();
      setTasks(prev => [created, ...prev]);
      setDescription('');
      setPriority('');
      setCategory('');
      setDeadline('');
      setShowStoredTasks(true);
    } catch (e) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className={styles.app}>
      <Header />
      <main className={styles.container}>
        <header className={styles.header}>
          <h1>AI-Assisted Smart To-Do</h1>
          <p className={styles.subtitle}>Let AI help organize your tasks efficiently</p>
        </header>

        <form className={styles.form} onSubmit={handleSubmit}>
          <div className={styles.formGroup}>
            <label className={styles.label}>
              Task Description
              <div className={styles.textareaWrapper}>
                <textarea
                  className={styles.textarea}
                  value={description}
                  onChange={e => setDescription(e.target.value)}
                  placeholder="What would you like to accomplish? Click the mic to use voice input"
                  required
                />
                <button
                  type="button"
                  className={`${styles.micButton} ${isRecording ? styles.recording : ''}`}
                  onClick={handleMicClick}
                  title={isRecording ? 'Stop recording' : 'Start recording'}
                >
                  <i className={`fas fa-microphone${isRecording ? '-slash' : ''}`} />
                </button>
              </div>
            </label>
          </div>

          <div className={styles.controls}>
            <div className={styles.formGroup}>
              <label className={styles.label}>
                Priority
                <select className={styles.select} value={priority} onChange={e => setPriority(e.target.value)}>
                  <option value="">(let AI choose)</option>
                  <option value="HIGH">High</option>
                  <option value="MEDIUM">Medium</option>
                  <option value="LOW">Low</option>
                </select>
              </label>
            </div>

            <div className={styles.formGroup}>
              <label className={styles.label}>
                Category
                <select className={styles.select} value={category} onChange={e => setCategory(e.target.value)}>
                  <option value="">(let AI choose)</option>
                  <option value="Work">Work</option>
                  <option value="Personal">Personal</option>
                  <option value="Home">Home</option>
                  <option value="Health">Health</option>
                  <option value="Other">Other</option>
                </select>
              </label>
            </div>

            <div className={styles.formGroup}>
              <label className={styles.label}>
                Deadline
                <input type="datetime-local" className={styles.select} value={deadline} onChange={e => setDeadline(e.target.value)} />
              </label>
            </div>
          </div>

          <div className={styles.formGroup}>
            <button type="submit" className={styles.button} disabled={loading || !description.trim()}>
              {loading ? 'Adding...' : 'Add Task'}
            </button>
          </div>
        </form>

        {error && <div className={styles.error}>{error}</div>}

        <div className={styles.storedTasksSection}>
          <button
            className={styles.storedTasksButton}
            onClick={() => {
              setShowStoredTasks(s => {
                const next = !s;
                if (next) fetchTasks();
                return next;
              });
            }}
          >
            {showStoredTasks ? 'Hide Stored Tasks' : 'Show Stored Tasks'}
          </button>
        </div>

        {showStoredTasks && (
          <>
            <TaskFilters
              searchTerm={searchTerm}
              setSearchTerm={setSearchTerm}
              filterCategory={filterCategory}
              setFilterCategory={setFilterCategory}
              filterPriority={filterPriority}
              setFilterPriority={setFilterPriority}
              showCompleted={showCompleted}
              setShowCompleted={setShowCompleted}
            />

            <section className={styles.taskList}>
              {loading && tasks.length === 0 ? (
                <div className={styles.emptyState}>Loading tasks</div>
              ) : tasks.length === 0 ? (
                <div className={styles.emptyState}>
                  <i className="fas fa-tasks" />
                  <p>No tasks yet.</p>
                </div>
              ) : (
                tasks.map(task => (
                  <Task
                    key={task.id}
                    task={task}
                    onToggleComplete={handleToggleComplete}
                    onEdit={handleEdit}
                    onDuplicate={handleDuplicate}
                    onDelete={handleDelete}
                  />
                ))
              )}
            </section>
          </>
        )}
      </main>

      <button className={styles.themeToggle} onClick={toggleDarkMode} title={darkMode ? 'Switch to Light' : 'Switch to Dark'}>
        <i className={`fas fa-${darkMode ? 'sun' : 'moon'}`} />
      </button>
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}
