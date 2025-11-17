import React, { useState } from 'react'
import styles from './Header.module.css'

export default function Header() {
  const [activeSection, setActiveSection] = useState('home')

  const handleNavClick = (section) => {
    setActiveSection(section)
  }

  return (
    <header className={styles.header}>
      <div className={styles.container}>
        <div className={styles.logo}>
          Smart Tasks
        </div>
        <nav className={styles.nav}>
          <a 
            href="#" 
            className={`${styles.navLink} ${activeSection === 'home' ? styles.active : ''}`}
            onClick={() => handleNavClick('home')}
          >
            Home
          </a>
          <a 
            href="#" 
            className={`${styles.navLink} ${activeSection === 'about' ? styles.active : ''}`}
            onClick={() => handleNavClick('about')}
          >
            About
          </a>
          <a 
            href="#" 
            className={`${styles.navLink} ${activeSection === 'help' ? styles.active : ''}`}
            onClick={() => handleNavClick('help')}
          >
            Help
          </a>
        </nav>
        <div className={styles.social}>
          <a href="https://facebook.com" target="_blank" rel="noopener noreferrer" className={styles.socialLink}>
            <i className="fab fa-facebook-f"></i>
          </a>
          <a href="https://twitter.com" target="_blank" rel="noopener noreferrer" className={styles.socialLink}>
            <i className="fab fa-twitter"></i>
          </a>
          <a href="https://instagram.com" target="_blank" rel="noopener noreferrer" className={styles.socialLink}>
            <i className="fab fa-instagram"></i>
          </a>
        </div>
      </div>

      {activeSection === 'about' && (
        <div className={styles.sectionContent}>
          <h2>About Smart Tasks</h2>
          <p>Smart Tasks is an AI-powered task management application that helps you organize and prioritize your daily activities efficiently. Our AI assistant analyzes your tasks and suggests the best way to categorize and prioritize them.</p>
        </div>
      )}

      {activeSection === 'help' && (
        <div className={styles.sectionContent}>
          <h2>Help & Support</h2>
          <div className={styles.helpSection}>
            <h3>Getting Started</h3>
            <ul>
              <li>Enter your task description in the text area</li>
              <li>Let AI choose the priority and category, or select them manually</li>
              <li>Set a deadline if needed</li>
              <li>Click "Add New Task" to create your task</li>
            </ul>
            <h3>Features</h3>
            <ul>
              <li>AI-powered task categorization</li>
              <li>Smart priority assignment</li>
              <li>Deadline management</li>
              <li>Clean and intuitive interface</li>
            </ul>
          </div>
        </div>
      )}
    </header>
  )
}