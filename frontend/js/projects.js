import { ProjectsAPI } from './api.js';
import {
  clearFieldError,
  createElement,
  createStatusBadge,
  setButtonLoading,
  showEmptyState,
  showErrorState,
  showFieldError,
  showLoadingState,
  showToast,
} from './main.js';

const projectList = document.getElementById('projects-list');
const projectFormSection = document.getElementById('project-form-section');
const projectForm = document.getElementById('project-form');
const formHeading = document.getElementById('form-heading');
const submitButton = document.getElementById('project-submit-btn');
const newProjectButton = document.getElementById('btn-new-project');
const cancelProjectButton = document.getElementById('project-cancel-btn');
const nameInput = document.getElementById('project-name');
const descriptionInput = document.getElementById('project-description');
const statusInput = document.getElementById('project-status');

let editingProjectId = null;

function showForm(project = null) {
  editingProjectId = project ? project.id : null;
  formHeading.textContent = project ? 'Edit Project' : 'New Project';
  submitButton.textContent = project ? 'Update Project' : 'Create Project';

  projectForm.reset();
  nameInput.value = project?.name || '';
  descriptionInput.value = project?.description || '';
  statusInput.value = project?.status || 'Pending';

  clearFieldError('project-name-error');
  projectFormSection.hidden = false;
  nameInput.focus();
}

function hideForm() {
  projectFormSection.hidden = true;
  projectForm.reset();
  editingProjectId = null;
  clearFieldError('project-name-error');
}

function renderProjects(projects) {
  projectList.replaceChildren();

  if (!projects.length) {
    showEmptyState(projectList, 'No projects yet. Create a project to get started.');
    return;
  }

  projects.forEach((project) => {
    const card = createElement('article', { className: 'project-card' });
    const header = createElement('div', { className: 'project-card-header' });
    const titleGroup = createElement('div');
    const title = createElement('h3', { className: 'project-card-name' }, project.name);
    const created = createElement('p', { className: 'project-card-meta' }, project.created_at ? `Created ${new Date(project.created_at).toLocaleDateString()}` : '');
    const description = createElement('p', { className: 'project-card-desc' }, project.description || 'No description provided.');
    const actions = createElement('div', { className: 'project-card-footer' });
    const editButton = createElement('button', { className: 'btn btn-sm btn-secondary', type: 'button' }, 'Edit');
    const deleteButton = createElement('button', { className: 'btn btn-sm btn-danger', type: 'button' }, 'Delete');

    editButton.addEventListener('click', () => showForm(project));
    deleteButton.addEventListener('click', () => deleteProject(project.id));

    titleGroup.append(title, created);
    header.append(titleGroup, createStatusBadge(project.status));
    actions.append(editButton, deleteButton);
    card.append(header, description, actions);
    projectList.appendChild(card);
  });
}

function validateForm() {
  clearFieldError('project-name-error');

  if (!nameInput.value.trim()) {
    showFieldError('project-name-error', 'Project name is required.');
    nameInput.focus();
    return false;
  }

  return true;
}

async function loadProjects() {
  showLoadingState(projectList, 'Loading projects...');

  try {
    const projects = await ProjectsAPI.getAll();
    renderProjects(projects);
  } catch (error) {
    showErrorState(projectList, error.message);
    showToast(`Unable to load projects: ${error.message}`, 'error');
  }
}

async function saveProject(event) {
  event.preventDefault();
  if (!validateForm()) return;

  const payload = {
    name: nameInput.value.trim(),
    description: descriptionInput.value.trim() || null,
    status: statusInput.value,
  };

  setButtonLoading(submitButton, true, 'Saving...');

  try {
    if (editingProjectId) {
      await ProjectsAPI.update(editingProjectId, payload);
      showToast('Project updated successfully.', 'success');
    } else {
      await ProjectsAPI.create(payload);
      showToast('Project created successfully.', 'success');
    }

    hideForm();
    await loadProjects();
  } catch (error) {
    showToast(`Unable to save project: ${error.message}`, 'error');
  } finally {
    setButtonLoading(submitButton, false);
  }
}

async function deleteProject(projectId) {
  if (!window.confirm('Delete this project and its tasks?')) return;

  try {
    await ProjectsAPI.remove(projectId);
    showToast('Project deleted successfully.', 'success');
    await loadProjects();
  } catch (error) {
    showToast(`Unable to delete project: ${error.message}`, 'error');
  }
}

newProjectButton.addEventListener('click', () => showForm());
cancelProjectButton.addEventListener('click', hideForm);
projectForm.addEventListener('submit', saveProject);
window.addEventListener('DOMContentLoaded', loadProjects, { once: true });
