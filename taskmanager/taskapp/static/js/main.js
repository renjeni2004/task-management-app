/* ============================================================
   TaskFlow — Main JavaScript
   ============================================================ */

'use strict';

/* ============================================================
   UTILITY: Get CSRF Cookie
   ============================================================ */
function getCookie(name) {
  let value = null;
  document.cookie.split(';').forEach(function (cookie) {
    cookie = cookie.trim();
    if (cookie.startsWith(name + '=')) {
      value = decodeURIComponent(cookie.split('=')[1]);
    }
  });
  return value;
}

/* ============================================================
   UTILITY: AJAX Status Update
   ============================================================ */
function updateTaskStatus(taskId, newStatus, callback) {
  fetch('/task/status/' + taskId + '/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken'),
    },
    body: JSON.stringify({ status: newStatus }),
  })
    .then(function (response) {
      return response.json();
    })
    .then(function (data) {
      if (callback) callback(data);
    })
    .catch(function (err) {
      console.error('Status update failed:', err);
    });
}

/* ============================================================
   DASHBOARD: Checkbox Quick-Toggle
   ============================================================ */
function initTaskCheckboxes() {
  document.querySelectorAll('.task-check').forEach(function (checkbox) {
    checkbox.addEventListener('change', function () {
      var taskId = this.dataset.id;
      var newStatus = this.checked ? 'done' : 'todo';
      var titleEl = document.querySelector('#task-' + taskId + ' h6');

      updateTaskStatus(taskId, newStatus, function (data) {
        if (data.success && titleEl) {
          if (newStatus === 'done') {
            titleEl.classList.add('task-title-done');
          } else {
            titleEl.classList.remove('task-title-done');
          }
        }
      });
    });
  });
}

/* ============================================================
   DASHBOARD: Dropdown Status Change
   ============================================================ */
function initStatusDropdowns() {
  document.querySelectorAll('.status-change').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      var taskId = this.dataset.id;
      var newStatus = this.dataset.status;

      updateTaskStatus(taskId, newStatus, function () {
        location.reload();
      });
    });
  });
}

/* ============================================================
   KANBAN: Drag and Drop
   ============================================================ */
function initKanban() {
  var draggedCard = null;

  /* Attach drag events to all kanban cards */
  document.querySelectorAll('.kanban-card').forEach(function (card) {
    card.addEventListener('dragstart', function () {
      draggedCard = card;
      setTimeout(function () {
        card.classList.add('dragging');
      }, 0);
    });

    card.addEventListener('dragend', function () {
      card.classList.remove('dragging');
      draggedCard = null;
    });
  });

  /* Attach drop-zone events to all columns */
  document.querySelectorAll('.kanban-col-body').forEach(function (col) {
    col.addEventListener('dragover', function (e) {
      e.preventDefault();
      col.classList.add('drag-over');
    });

    col.addEventListener('dragleave', function () {
      col.classList.remove('drag-over');
    });

    col.addEventListener('drop', function (e) {
      e.preventDefault();
      col.classList.remove('drag-over');

      if (!draggedCard) return;

      var newStatus = col.dataset.status;
      var taskId = draggedCard.dataset.id;
      var oldStatus = draggedCard.dataset.status;

      if (newStatus === oldStatus) return;

      /* Move card in DOM */
      var addBtn = col.querySelector('.add-card-btn');
      col.insertBefore(draggedCard, addBtn);
      draggedCard.dataset.status = newStatus;

      /* Update card visual for done state */
      var titleEl = draggedCard.querySelector('h6');
      if (newStatus === 'done') {
        draggedCard.style.opacity = '0.7';
        if (titleEl) titleEl.style.textDecoration = 'line-through';
      } else {
        draggedCard.style.opacity = '1';
        if (titleEl) titleEl.style.textDecoration = 'none';
      }

      /* Update column counts */
      updateKanbanCounts();

      /* Persist to server */
      updateTaskStatus(taskId, newStatus, null);
    });
  });
}

/* Update task count badges on each kanban column */
function updateKanbanCounts() {
  ['todo', 'in_progress', 'done'].forEach(function (status) {
    var col = document.getElementById('col-' + status);
    if (!col) return;
    var count = col.querySelectorAll('.kanban-card').length;
    var badge = col.closest('.kanban-col').querySelector('.count-badge');
    if (badge) badge.textContent = count;
  });
}

/* Open Add Task modal pre-set to a specific column's status */
function openAddModal(status) {
  var select = document.getElementById('modal-status-select');
  if (select) select.value = status;
  var modalEl = document.getElementById('addTaskModal');
  if (modalEl) {
    var modal = new bootstrap.Modal(modalEl);
    modal.show();
  }
}

/* ============================================================
   TOASTS: Auto-show Bootstrap toasts
   ============================================================ */
function initToasts() {
  document.querySelectorAll('.toast').forEach(function (el) {
    new bootstrap.Toast(el, { delay: 3500 }).show();
  });
}

/* ============================================================
   CONFIRM DELETES: Prevent accidental deletion
   ============================================================ */
function initDeleteConfirms() {
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });
}

/* ============================================================
   SEARCH: Clear button visibility
   ============================================================ */
function initSearch() {
  var searchInput = document.querySelector('input[name="q"]');
  var clearBtn = document.getElementById('search-clear');
  if (!searchInput || !clearBtn) return;

  searchInput.addEventListener('input', function () {
    clearBtn.style.display = this.value.length > 0 ? 'inline-block' : 'none';
  });
}

/* ============================================================
   INIT: Run everything on DOM ready
   ============================================================ */
document.addEventListener('DOMContentLoaded', function () {
  initToasts();
  initDeleteConfirms();
  initSearch();

  /* Dashboard-specific */
  if (document.querySelector('.task-check')) {
    initTaskCheckboxes();
  }
  if (document.querySelector('.status-change')) {
    initStatusDropdowns();
  }

  /* Kanban-specific */
  if (document.querySelector('.kanban-wrapper')) {
    initKanban();
  }
});
