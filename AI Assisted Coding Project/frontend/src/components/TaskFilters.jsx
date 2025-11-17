import React from 'react';
import styles from '../App.module.css';

export default function TaskFilters({
  searchTerm,
  setSearchTerm,
  filterCategory,
  setFilterCategory,
  filterPriority,
  setFilterPriority,
  showCompleted,
  setShowCompleted
}) {
  return (
    <div className={styles.filters}>
      <div className={styles.filterGroup}>
        <input
          type="text"
          className={styles.searchInput}
          value={searchTerm}
          onChange={e => setSearchTerm(e.target.value)}
          placeholder="Search tasks..."
        />
      </div>

      <div className={styles.filterRow}>
        <div className={styles.filterGroup}>
          <select
            className={styles.select}
            value={filterCategory}
            onChange={e => setFilterCategory(e.target.value)}
          >
            <option value="">All Categories</option>
            <option value="Work">Work</option>
            <option value="Personal">Personal</option>
            <option value="Finance">Finance</option>
            <option value="Home">Home</option>
            <option value="Health">Health</option>
            <option value="Errand">Errand</option>
            <option value="Other">Other</option>
          </select>
        </div>

        <div className={styles.filterGroup}>
          <select
            className={styles.select}
            value={filterPriority}
            onChange={e => setFilterPriority(e.target.value)}
          >
            <option value="">All Priorities</option>
            <option value="HIGH">High Priority</option>
            <option value="MEDIUM">Medium Priority</option>
            <option value="LOW">Low Priority</option>
          </select>
        </div>

        <div className={styles.filterGroup}>
          <label className={styles.checkboxLabel}>
            <input
              type="checkbox"
              checked={showCompleted}
              onChange={e => setShowCompleted(e.target.checked)}
            />
            Show Completed
          </label>
        </div>
      </div>
    </div>
  );
}