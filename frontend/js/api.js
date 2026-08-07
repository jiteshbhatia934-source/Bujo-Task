const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

function buildQuery(params = {}) {
  const query = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, String(value));
    }
  });

  const queryString = query.toString();
  return queryString ? `?${queryString}` : "";
}

async function parseError(response) {
  try {
    const payload = await response.json();

    if (typeof payload.detail === "string") {
      return payload.detail;
    }

    if (Array.isArray(payload.detail)) {
      return payload.detail
        .map((item) => item.msg || item.message || "Validation error")
        .join(", ");
    }

    if (payload.message) {
      return payload.message;
    }
  } catch (_) {
    // Ignore JSON parse errors
  }

  return `Request failed with status ${response.status}`;
}

async function request(endpoint, { method = "GET", body } = {}) {
  const options = {
    method,
  };

  // Only send Content-Type when there is a request body
  if (body !== undefined) {
    options.headers = {
      "Content-Type": "application/json",
    };
    options.body = JSON.stringify(body);
  }

  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, options);
  } catch {
    throw new Error(
      "Backend is not reachable. Start the FastAPI server and try again."
    );
  }

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  if (response.status === 204) {
    return null;
  }

  const contentType = response.headers.get("content-type") || "";

  if (contentType.includes("application/json")) {
    return response.json();
  }

  return null;
}

/* ===========================
   Users
=========================== */

export const UsersAPI = {
  getAll() {
    return request("/users/");
  },
};

/* ===========================
   Projects
=========================== */

export const ProjectsAPI = {
  getAll() {
    return request("/projects/");
  },

  getById(id) {
    return request(`/projects/${id}`);
  },

  create(data) {
    return request("/projects/", {
      method: "POST",
      body: data,
    });
  },

  update(id, data) {
    return request(`/projects/${id}`, {
      method: "PUT",
      body: data,
    });
  },

  remove(id) {
    return request(`/projects/${id}`, {
      method: "DELETE",
    });
  },
};

/* ===========================
   Tasks
=========================== */

export const TasksAPI = {
  getAll(filters = {}) {
    return request(`/tasks/${buildQuery(filters)}`);
  },

  getById(id) {
    return request(`/tasks/${id}`);
  },

  create(data) {
    return request("/tasks/", {
      method: "POST",
      body: data,
    });
  },

  update(id, data) {
    return request(`/tasks/${id}`, {
      method: "PUT",
      body: data,
    });
  },

  remove(id) {
    return request(`/tasks/${id}`, {
      method: "DELETE",
    });
  },

  search(query, field = "title", algorithm = "linear_search") {
    return request(
      `/tasks/search${buildQuery({
        query,
        field,
        algorithm,
      })}`
    );
  },

  sorted(sortBy = "created_at", algorithm = "merge_sort", reverse = false) {
    return request(
      `/tasks/sorted${buildQuery({
        sort_by: sortBy,
        algorithm,
        reverse,
      })}`
    );
  },

  quickAdd(text) {
    return request("/ai/tasks/quick-add", {
      method: "POST",
      body: {
        text,
      },
    });
  },
};

/* ===========================
   Statistics
=========================== */

export const StatisticsAPI = {
  getAll() {
    return request("/statistics/");
  },
};