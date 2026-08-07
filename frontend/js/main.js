export function createElement(tag, attrs = {}, text = '') {
  const element = document.createElement(tag);

  Object.entries(attrs).forEach(([key, value]) => {
    if (value === undefined || value === null) return;
    if (key === 'className') {
      element.className = value;
    } else {
      element.setAttribute(key, String(value));
    }
  });

  if (text !== '') {
    element.textContent = text;
  }

  return element;
}

export function setButtonLoading(button, isLoading, loadingText = 'Loading...') {
  if (!button) return;

  if (isLoading) {
    button.dataset.originalText = button.textContent;
    button.textContent = loadingText;
    button.disabled = true;
    return;
  }

  button.textContent = button.dataset.originalText || button.textContent;
  button.disabled = false;
  delete button.dataset.originalText;
}

export function showLoadingState(container, message = 'Loading...') {
  container.replaceChildren(createElement('p', { className: 'state-message' }, message));
}

export function showEmptyState(container, message = 'No items found.') {
  container.replaceChildren(createElement('p', { className: 'state-message' }, message));
}

export function showErrorState(container, message) {
  container.replaceChildren(createElement('p', { className: 'state-message state-message-error' }, message));
}

export function showToast(message, type = 'info') {
  const region = document.getElementById('toast-region') || createToastRegion();
  const toast = createElement('div', { className: `toast toast-${type}`, role: 'status' }, message);

  region.appendChild(toast);
  window.setTimeout(() => {
    toast.remove();
  }, 4000);
}

export function showFieldError(errorElementId, message) {
  const errorElement = document.getElementById(errorElementId);
  if (errorElement) {
    errorElement.textContent = message;
  }
}

export function clearFieldError(errorElementId) {
  const errorElement = document.getElementById(errorElementId);
  if (errorElement) {
    errorElement.textContent = '';
  }
}

export function createPriorityBadge(priority) {
  const normalized = normalizeToken(priority);
  return createElement('span', { className: `badge badge-priority-${normalized}` }, priority || 'Unknown');
}

export function createStatusBadge(status) {
  const normalized = normalizeToken(status);
  return createElement('span', { className: `badge badge-status-${normalized}` }, status || 'Unknown');
}

export function formatDate(value) {
  if (!value) return '';

  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;

  return new Intl.DateTimeFormat('en', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(date);
}

function createToastRegion() {
  const region = createElement('div', {
    id: 'toast-region',
    className: 'toast-region',
    'aria-live': 'polite',
    'aria-label': 'Notifications',
  });
  document.body.appendChild(region);
  return region;
}

function normalizeToken(value) {
  return String(value || 'unknown').trim().toLowerCase().replace(/\s+/g, '-');
}
