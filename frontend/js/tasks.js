import { ProjectsAPI, TasksAPI } from './api.js';
import {
  clearFieldError,
  createElement,
  createPriorityBadge,
  createStatusBadge,
  formatDate,
  setButtonLoading,
  showEmptyState,
  showErrorState,
  showFieldError,
  showLoadingState,
  showToast,
} from './main.js';

const tasksList = document.getElementById('tasks-list');
const taskFormSection = document.getElementById('task-form-section');
const quickAddSection = document.getElementById('quick-add-section');
const taskForm = document.getElementById('task-form');
const quickAddForm = document.getElementById('quick-add-form');
const taskFormHeading = document.getElementById('task-form-heading');
const taskSubmitButton = document.getElementById('task-submit-btn');
const quickAddSubmitButton = document.getElementById('quick-add-submit');
const newTaskButton = document.getElementById('btn-new-task');
const cancelTaskButton = document.getElementById('task-cancel-btn');
const quickAddButton = document.getElementById('btn-quick-add');
const cancelQuickAddButton = document.getElementById('quick-add-cancel');
const filterPriority = document.getElementById('filter-priority');
const filterStatus = document.getElementById('filter-status');
const sortBy = document.getElementById('sort-by');
const sortAlgorithm = document.getElementById('sort-algorithm');
const reverseSort = document.getElementById('reverse-sort');
const searchInput = document.getElementById('search-input');
const searchField = document.getElementById('search-field');
const searchAlgorithm = document.getElementById('search-algo');
const searchButton = document.getElementById('btn-search');
const titleInput = document.getElementById('task-title');
const descriptionInput = document.getElementById('task-description');
const priorityInput = document.getElementById('task-priority');
const statusInput = document.getElementById('task-status');
const dueDateInput = document.getElementById('task-due-date');
const projectInput = document.getElementById('task-project');
const userInput = document.getElementById('task-user');
const quickDescriptionInput = document.getElementById('quick-description');

let projects = [];
let tasks = [];
let visibleTasks = [];
let editingTaskId = null;

function showTaskForm(task = null) {
  editingTaskId = task ? task.id : null;
  taskFormHeading.textContent = task ? 'Edit Task' : 'New Task';
  taskSubmitButton.textContent = task ? 'Update Task' : 'Create Task';
  quickAddSection.hidden = true;
  taskForm.reset();

  titleInput.value = task?.title || '';
  descriptionInput.value = task?.description || '';
  priorityInput.value = task?.priority || "medium";
  statusInput.value = task?.status || "todo";
  dueDateInput.value = task?.due_date || '';
  projectInput.value = task?.project_id || '';
  userInput.value = task?.user_id || '';

  clearTaskErrors();
  taskFormSection.hidden = false;
  titleInput.focus();
}

function hideTaskForm() {
  taskFormSection.hidden = true;
  taskForm.reset();
  editingTaskId = null;
  clearTaskErrors();
}

function showQuickAdd() {
  taskFormSection.hidden = true;
  quickAddForm.reset();
  clearFieldError('quick-description-error');
  quickAddSection.hidden = false;
  quickDescriptionInput.focus();
}

function hideQuickAdd() {
  quickAddSection.hidden = true;
  quickAddForm.reset();
  clearFieldError('quick-description-error');
}

function renderTasks(items) {
  tasksList.replaceChildren();

  if (!items.length) {
    showEmptyState(tasksList, 'No tasks found. Create one or adjust filters.');
    return;
  }

  items.forEach((task) => {
    const card = createElement('article', { className: 'task-card' });
    const body = createElement('div', { className: 'task-card-body' });
    const title = createElement('h3', { className: 'task-card-title' }, task.title);
    const description = createElement('p', { className: 'task-card-desc' }, task.description || 'No description provided.');
    const meta = createElement('div', { className: 'task-card-meta' });
    const actions = createElement('div', { className: 'task-card-actions' });
    const editButton = createElement('button', { className: 'btn btn-sm btn-secondary', type: 'button' }, 'Edit');
    const deleteButton = createElement('button', { className: 'btn btn-sm btn-danger', type: 'button' }, 'Delete');

    meta.append(createPriorityBadge(task.priority), createStatusBadge(task.status));

    if (task.due_date) {
      meta.appendChild(createElement('span', { className: 'task-card-meta-item' }, `Due ${formatDate(task.due_date)}`));
    }

    const projectName = projects.find((project) => Number(project.id) === Number(task.project_id))?.name;
    if (projectName) {
      meta.appendChild(createElement('span', { className: 'task-card-meta-item' }, projectName));
    }

    if (task.user_id) {
      meta.appendChild(createElement('span', { className: 'task-card-meta-item' }, `User ${task.user_id}`));
    }

    editButton.addEventListener('click', () => showTaskForm(task));
    deleteButton.addEventListener('click', () => deleteTask(task.id));

    actions.append(editButton, deleteButton);
    body.append(title, description, meta);
    card.append(body, actions);
    tasksList.appendChild(card);
  });
}

function applyFilters(source = visibleTasks.length ? visibleTasks : tasks) {
  let result = source.slice();

  if (filterPriority.value) {
    result = result.filter((task) => task.priority === filterPriority.value);
  }

  if (filterStatus.value) {
    result = result.filter((task) => task.status === filterStatus.value);
  }

  renderTasks(result);
}

function validateTaskForm() {
  clearTaskErrors();
  let valid = true;

  if (!titleInput.value.trim()) {
    showFieldError('task-title-error', 'Task title is required.');
    valid = false;
  }

  if (!projectInput.value || Number(projectInput.value) < 1) {
    showFieldError('task-project-error', 'A valid project is required.');
    valid = false;
  }

  if (!valid) {
    (titleInput.value.trim() ? projectInput : titleInput).focus();
  }

  return valid;
}

function clearTaskErrors() {
  clearFieldError('task-title-error');
  clearFieldError('task-project-error');
}

function buildTaskPayload() {
  return {
    title: titleInput.value.trim(),
    description: descriptionInput.value.trim() || null,
    priority: priorityInput.value,
    status: statusInput.value,
    due_date: dueDateInput.value || null,
    project_id: Number(projectInput.value),
    user_id: userInput.value.trim() ? Number(userInput.value) : null,
  };
}

async function loadProjects() {
  try {
    projects = await ProjectsAPI.getAll();
    populateProjectSelect(projects);
  } catch (error) {
    showToast(`Unable to load projects: ${error.message}`, 'error');
  }
}

function populateProjectSelect(items) {
  projectInput.replaceChildren(createElement('option', { value: '' }, 'Select project'));

  items.forEach((project) => {
    projectInput.appendChild(createElement('option', { value: project.id }, project.name));
  });
}

async function loadTasks() {
  const cached = localStorage.getItem('taskflow_tasks_cache');
  if (cached) {
    try {
      tasks = JSON.parse(cached);
      visibleTasks = tasks.slice();
      applyFilters(visibleTasks);
    } catch (e) {
      showLoadingState(tasksList, 'Loading tasks...');
    }
  } else {
    showLoadingState(tasksList, 'Loading tasks...');
  }

  try {
    tasks = await TasksAPI.getAll();
    localStorage.setItem('taskflow_tasks_cache', JSON.stringify(tasks));
    visibleTasks = tasks.slice();
    applyFilters(visibleTasks);
  } catch (error) {
    if (!cached) {
      showErrorState(tasksList, error.message);
    }
    showToast(`Unable to load tasks: ${error.message}`, 'error');
  }
}

async function searchTasks() {
  const query = searchInput.value.trim();
  if (!query) {
    visibleTasks = tasks.slice();
    applyFilters(visibleTasks);
    return;
  }

  setButtonLoading(searchButton, true, 'Searching...');

  try {
    visibleTasks = await TasksAPI.search(query, searchField.value, searchAlgorithm.value);
    applyFilters(visibleTasks);
  } catch (error) {
    showToast(`Search failed: ${error.message}`, 'error');
  } finally {
    setButtonLoading(searchButton, false);
  }
}

async function sortTasks() {
  try {
    visibleTasks = await TasksAPI.sorted(sortBy.value, sortAlgorithm.value, reverseSort.checked);
    applyFilters(visibleTasks);
  } catch (error) {
    showToast(`Sort failed: ${error.message}`, 'error');
  }
}

async function saveTask(event) {
  event.preventDefault();
  if (!validateTaskForm()) return;

  setButtonLoading(taskSubmitButton, true, 'Saving...');

  try {
    if (editingTaskId) {
      await TasksAPI.update(editingTaskId, buildTaskPayload());
      showToast('Task updated successfully.', 'success');
    } else {
      await TasksAPI.create(buildTaskPayload());
      showToast('Task created successfully.', 'success');
    }

    hideTaskForm();
    await loadTasks();
  } catch (error) {
    showToast(`Unable to save task: ${error.message}`, 'error');
  } finally {
    setButtonLoading(taskSubmitButton, false);
  }
}

async function quickAddTask(event) {
  event.preventDefault();
  clearFieldError('quick-description-error');

  const text = quickDescriptionInput.value.trim();
  if (!text) {
    showFieldError('quick-description-error', 'Quick Add text is required.');
    quickDescriptionInput.focus();
    return;
  }

  setButtonLoading(quickAddSubmitButton, true, 'Adding...');

  try {
    const response = await TasksAPI.quickAdd(text);
    showToast(response?.message || 'Task created successfully.', 'success');
    hideQuickAdd();
    await loadTasks();
  } catch (error) {
    showToast(`Unable to add task: ${error.message}`, 'error');
  } finally {
    setButtonLoading(quickAddSubmitButton, false);
  }
}

async function deleteTask(taskId) {
  if (!window.confirm('Delete this task?')) return;

  try {
    await TasksAPI.remove(taskId);
    showToast('Task deleted successfully.', 'success');
    await loadTasks();
  } catch (error) {
    showToast(`Unable to delete task: ${error.message}`, 'error');
  }
}

newTaskButton.addEventListener('click', () => showTaskForm());
cancelTaskButton.addEventListener('click', hideTaskForm);
quickAddButton.addEventListener('click', showQuickAdd);
cancelQuickAddButton.addEventListener('click', hideQuickAdd);
taskForm.addEventListener('submit', saveTask);
quickAddForm.addEventListener('submit', quickAddTask);
searchButton.addEventListener('click', searchTasks);
searchInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    searchTasks();
  }
});
filterPriority.addEventListener('change', () => applyFilters());
filterStatus.addEventListener('change', () => applyFilters());
sortBy.addEventListener('change', sortTasks);
sortAlgorithm.addEventListener('change', sortTasks);
reverseSort.addEventListener('change', sortTasks);

window.addEventListener('DOMContentLoaded', async () => {
  await loadProjects();
  await loadTasks();
}, { once: true });
