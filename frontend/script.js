const API_BASE_URL =
  window.TASK_MANAGER_API_BASE_URL || "https://task-manager-lc9i.onrender.com";

const el = {
  errorBanner: document.getElementById("errorBanner"),
  taskForm: document.getElementById("taskForm"),
  titleInput: document.getElementById("titleInput"),
  descriptionInput: document.getElementById("descriptionInput"),
  addTaskBtn: document.getElementById("addTaskBtn"),
  initialLoading: document.getElementById("initialLoading"),
  tasksList: document.getElementById("tasksList"),
  tasksCount: document.getElementById("tasksCount"),
};

// Prevent duplicate rapid clicks by tracking in-flight requests.
const inFlight = new Set();

function setError(message) {
  if (!message) {
    el.errorBanner.style.display = "none";
    el.errorBanner.textContent = "";
    return;
  }
  el.errorBanner.textContent = message;
  el.errorBanner.style.display = "block";
}

function setInitialLoading(isLoading) {
  el.initialLoading.style.display = isLoading ? "block" : "none";
}

function formatCreatedAt(isoString) {
  if (!isoString) return "";
  const d = new Date(isoString);
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleString();
}

async function apiRequest(path, options) {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    ...options,
  });

  let data = null;
  try {
    data = await res.json();
  } catch {
    // Backend should return JSON; fallback message anyway.
    data = null;
  }

  if (!res.ok) {
    const message =
      (data && typeof data.error === "string" && data.error) ||
      `Request failed (${res.status})`;
    throw new Error(message);
  }

  return data;
}

function createTaskElement(task) {
  const li = document.createElement("li");
  li.className = "task";
  li.dataset.taskId = String(task.id);

  const badgeClass =
    task.status === "completed" ? "badgeCompleted" : "badgePending";

  const header = document.createElement("div");
  header.className = "taskHeader";

  const title = document.createElement("div");
  title.className = "taskTitle";
  title.textContent = task.title;

  const badge = document.createElement("span");
  badge.className = `badge ${badgeClass}`;
  badge.textContent =
    task.status === "completed" ? "Completed" : "Pending";

  header.appendChild(title);
  header.appendChild(badge);

  if (task.description) {
    const desc = document.createElement("p");
    desc.className = "taskDescription";
    desc.textContent = task.description;
    li.appendChild(header);
    li.appendChild(desc);
  } else {
    li.appendChild(header);
  }

  const actions = document.createElement("div");
  actions.className = "actions";

  const completeBtn = document.createElement("button");
  completeBtn.type = "button";
  completeBtn.className = "btn btnSecondary";
  completeBtn.dataset.action = "complete";
  completeBtn.dataset.id = String(task.id);
  completeBtn.dataset.defaultText = completeBtn.textContent;
  completeBtn.textContent = "Mark Complete";
  if (task.status === "completed") completeBtn.disabled = true;

  const deleteBtn = document.createElement("button");
  deleteBtn.type = "button";
  deleteBtn.className = "btn btnDanger";
  deleteBtn.dataset.action = "delete";
  deleteBtn.dataset.id = String(task.id);
  deleteBtn.dataset.defaultText = deleteBtn.textContent;
  deleteBtn.textContent = "Delete";

  actions.appendChild(completeBtn);
  actions.appendChild(deleteBtn);
  li.appendChild(actions);

  completeBtn.addEventListener("click", () => handleMarkComplete(task.id));
  deleteBtn.addEventListener("click", () => handleDeleteTask(task.id));

  const createdAt = formatCreatedAt(task.created_at);
  if (createdAt) {
    const meta = document.createElement("div");
    meta.className = "taskMeta";
    meta.textContent = `Created: ${createdAt}`;
    li.appendChild(meta);
  }

  return li;
}

async function loadTasks() {
  setError(null);
  setInitialLoading(true);
  try {
    const tasks = await apiRequest("/tasks", { method: "GET" });
    el.tasksList.innerHTML = "";
    el.tasksCount.textContent = `${tasks?.length || 0} tasks`;

    if (!tasks || tasks.length === 0) {
      const empty = document.createElement("li");
      empty.className = "empty";
      empty.textContent = "No tasks available.";
      el.tasksList.appendChild(empty);
      return;
    }

    for (const task of tasks) {
      el.tasksList.appendChild(createTaskElement(task));
    }
  } catch (err) {
    setError(err?.message || "Failed to load tasks.");
  } finally {
    setInitialLoading(false);
  }
}

async function handleAddTask(event) {
  event.preventDefault();
  setError(null);

  if (inFlight.has("add")) return;

  const title = el.titleInput.value.trim();
  const descriptionRaw = el.descriptionInput.value;
  const description = descriptionRaw === "" ? null : descriptionRaw.trim();

  if (!title) {
    setError("Title cannot be empty.");
    return;
  }
  if (title.length > 255) {
    setError("Title is too long (max 255 characters).");
    return;
  }
  if (description && description.length > 1000) {
    setError("Description is too long (max 1000 characters).");
    return;
  }

  inFlight.add("add");
  el.addTaskBtn.disabled = true;
  el.addTaskBtn.textContent = "Adding...";
  el.addTaskBtn.dataset.defaultText =
    el.addTaskBtn.dataset.defaultText || "Add Task";

  try {
    const created = await apiRequest("/tasks", {
      method: "POST",
      body: JSON.stringify({ title, description }),
    });

    // Update UI instantly: clear inputs + append the new task.
    el.titleInput.value = "";
    el.descriptionInput.value = "";

    // Refresh list to keep created_at sorting consistent.
    await loadTasks();
  } catch (err) {
    setError(err?.message || "Failed to add task.");
  } finally {
    inFlight.delete("add");
    el.addTaskBtn.disabled = false;
    el.addTaskBtn.textContent = el.addTaskBtn.dataset.defaultText || "Add Task";
  }
}

async function handleMarkComplete(taskId) {
  setError(null);

  const key = `complete:${taskId}`;
  if (inFlight.has(key)) return;
  inFlight.add(key);

  const btn = document.querySelector(
    `button[data-action="complete"][data-id="${taskId}"]`
  );
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Updating...";
  }

  try {
    const updated = await apiRequest(`/tasks/${taskId}`, {
      method: "PUT",
      body: JSON.stringify({ status: "completed" }),
    });

    // Update UI instantly without a full reload.
    const li = document.querySelector(`li[data-task-id="${taskId}"]`);
    if (li) {
      const badge = li.querySelector(".badge");
      if (badge) {
        badge.classList.remove("badgePending");
        badge.classList.add("badgeCompleted");
        badge.textContent = "Completed";
      }

      const completeBtn = li.querySelector(
        `button[data-action="complete"][data-id="${taskId}"]`
      );
      if (completeBtn) {
        completeBtn.disabled = true;
        completeBtn.textContent = "Mark Complete";
      }
    }
  } catch (err) {
    setError(err?.message || "Failed to update task.");
    // Fallback to sync UI with backend on error.
    await loadTasks();
  } finally {
    inFlight.delete(key);
    if (btn) {
      btn.textContent = btn.dataset.defaultText || "Mark Complete";
    }
  }
}

async function handleDeleteTask(taskId) {
  setError(null);

  const key = `delete:${taskId}`;
  if (inFlight.has(key)) return;
  inFlight.add(key);

  const btn = document.querySelector(
    `button[data-action="delete"][data-id="${taskId}"]`
  );
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Deleting...";
  }

  try {
    await apiRequest(`/tasks/${taskId}`, { method: "DELETE" });

    const li = document.querySelector(`li[data-task-id="${taskId}"]`);
    if (li) li.remove();

    // Ensure the UI reflects backend ordering/edge cases.
    // (Also covers concurrent changes like update after you rendered.)
    await loadTasks();
  } catch (err) {
    setError(err?.message || "Failed to delete task.");
    await loadTasks();
  } finally {
    inFlight.delete(key);
  }
}

el.taskForm.addEventListener("submit", handleAddTask);

// Initial bootstrap.
loadTasks();

