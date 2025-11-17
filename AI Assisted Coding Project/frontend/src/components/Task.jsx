import React from 'react';
import styles from '../App.module.css';
import { useTheme } from '../context/ThemeContext';

export default function Task({ task, onToggleComplete, onEdit, onDuplicate, onDelete }) {
  const { darkMode } = useTheme();
  const taskClass = `${styles.task} ${darkMode ? styles.taskDark : ''} ${task.is_completed ? styles.taskCompleted : ''}`;

  return (
    <div className={taskClass}>
      <div className={styles.taskHeader}>
        <div className={styles.taskCheckbox}>
          <input
            type="checkbox"
            checked={task.is_completed}
            onChange={() => onToggleComplete(task.id)}
            className={styles.checkbox}
          />
        </div>
        <div className={styles.taskTitle} style={{ textDecoration: task.is_completed ? 'line-through' : 'none' }}>
          {task.description}
        </div>
        <div className={styles.taskActions}>
          <button onClick={() => onEdit(task)} className={`${styles.actionButton} ${styles.editButton}`}>
            <i className="fas fa-edit"></i>
          </button>
          <button onClick={() => onDuplicate(task.id)} className={`${styles.actionButton} ${styles.duplicateButton}`}>
            <i className="fas fa-clone"></i>
          </button>
          <button onClick={() => onDelete(task.id)} className={`${styles.actionButton} ${styles.deleteButton}`}>
            <i className="fas fa-trash"></i>
          </button>
        </div>
      </div>

      <div className={styles.taskMeta}>
        <span className={`${styles.taskCategory} ${darkMode ? styles.tagDark : ''}`}>
          {task.category}
        </span>
        <span className={`${styles.taskPriority} ${darkMode ? styles.tagDark : ''}`}>
          {task.priority}
        </span>
        {task.deadline && (
          <span className={`${styles.taskDeadline} ${darkMode ? styles.tagDark : ''}`}>
            Due: {new Date(task.deadline).toLocaleString()}
          </span>
        )}
      </div>

      {task.ai_used && (
        <div className={`${styles.aiTag} ${darkMode ? styles.tagDark : ''}`}>
          <i className="fas fa-robot"></i>
          AI Enhanced
        </div>
      )}
    </div>
  );
}