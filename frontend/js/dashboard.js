import { ProjectsAPI, StatisticsAPI, TasksAPI } from './api.js';
import {
  createElement,
  createPriorityBadge,
  createStatusBadge,
  formatDate,
  setButtonLoading,
  showEmptyState,
  showErrorState,
  showLoadingState,
  showToast,
} from './main.js';

const statsElements = {
  users: document.getElementById('stat-users'),
  projects: document.getElementById('stat-projects'),
  tasks: document.getElementById('stat-tasks'),
  pending: document.getElementById('stat-pending'),
  inProgress: document.getElementById('stat-in-progress'),
  completed: document.getElementById('stat-completed'),
};

const recentProjectsContainer = document.getElementById('recent-projects');
const recentTasksContainer = document.getElementById('recent-tasks');
const refreshButton = document.getElementById('refresh-dashboard');

function renderProjects(projects) {
  recentProjectsContainer.replaceChildren();

  if (!projects.length) {
    showEmptyState(recentProjectsContainer, 'No projects available yet.');
    return;
  }

  projects.slice(-5).reverse().forEach((project) => {
    const card = createElement('article', { className: 'preview-card' });
    const title = createElement('h3', { className: 'preview-title' }, project.name);
    const description = createElement('p', { className: 'preview-copy' }, project.description || 'No description provided.');

    card.append(title, description, createStatusBadge(project.status));
    recentProjectsContainer.appendChild(card);
  });
}

function renderTasks(tasks) {
  recentTasksContainer.replaceChildren();

  if (!tasks.length) {
    showEmptyState(recentTasksContainer, 'No recent tasks available.');
    return;
  }

  tasks.slice(-5).reverse().forEach((task) => {
    const card = createElement('article', { className: 'preview-card' });
    const title = createElement('h3', { className: 'preview-title' }, task.title);
    const meta = createElement('div', { className: 'preview-meta' });

    meta.append(createPriorityBadge(task.priority), createStatusBadge(task.status));
    if (task.due_date) {
      meta.appendChild(createElement('span', { className: 'muted-text' }, `Due ${formatDate(task.due_date)}`));
    }

    card.append(title, meta);
    recentTasksContainer.appendChild(card);
  });
}

function updateStats(snapshot) {
  statsElements.users.textContent = snapshot.total_users ?? 0;
  statsElements.projects.textContent = snapshot.total_projects ?? 0;
  statsElements.tasks.textContent = snapshot.total_tasks ?? 0;
  statsElements.pending.textContent = snapshot.pending ?? 0;
  statsElements.inProgress.textContent = snapshot.in_progress ?? 0;
  statsElements.completed.textContent = snapshot.completed ?? 0;
}

async function loadDashboard() {
  showLoadingState(recentProjectsContainer, 'Loading recent projects...');
  showLoadingState(recentTasksContainer, 'Loading recent tasks...');
  setButtonLoading(refreshButton, true, 'Refreshing...');

  try {
    const [statistics, projects, tasks] = await Promise.all([
      StatisticsAPI.getAll(),
      ProjectsAPI.getAll(),
      TasksAPI.getAll(),
    ]);

    updateStats(statistics);
    renderProjects(projects);
    renderTasks(tasks);
  } catch (error) {
    showErrorState(recentProjectsContainer, error.message);
    showErrorState(recentTasksContainer, error.message);
    showToast(`Unable to load dashboard: ${error.message}`, 'error');
  } finally {
    setButtonLoading(refreshButton, false);
  }
}

refreshButton.addEventListener('click', loadDashboard);
window.addEventListener('DOMContentLoaded', loadDashboard, { once: true });
