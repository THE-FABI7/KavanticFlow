/**
 * board.js — Lógica Alpine.js para el tablero Kanban
 * Separado del HTML para mejor organización
 */

function taskBoard() {
  const today = new Date();

  return {
    // ── Estado de tabs
    activeTab: 'kanban',

    // ── Estado del modal
    showModal: false,
    mode: 'view',  // 'view' | 'create' | 'edit'
    task: null,

    // ── Datos (inyectados desde el template)
    tasksData:  TASKS_DATA,
    usersData:  USERS_DATA,
    statuses:   STATUSES,
    priorities: PRIORITIES,

    // ── Estado del calendario
    calYear:  today.getFullYear(),
    calMonth: today.getMonth(),
    calFilterUser: '',

    // ── Sidebar de detalles de día
    dayDetailOpen: false,
    dayDetailLabel: '',
    dayDetailTasks: [],

    // ══════════════════════════════════════════════════════════════
    // ── Métodos del Modal
    // ══════════════════════════════════════════════════════════════
    
    openCreate() {
      this.mode = 'create';
      this.task = null;
      this.showModal = true;
    },

    openView(taskId) {
      this.task = this.tasksData.find(t => t.id === taskId) || null;
      this.mode = 'view';
      this.showModal = true;
    },

    closeModal() {
      this.showModal = false;
      this.task = null;
    },

    confirmDelete(taskId) {
      if (confirm('¿Eliminar esta tarea? Esta acción no se puede deshacer.')) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/tasks/${taskId}/delete`;
        document.body.appendChild(form);
        form.submit();
      }
    },

    // ══════════════════════════════════════════════════════════════
    // ── Helpers de Usuario
    // ══════════════════════════════════════════════════════════════

    getUserName(uid) {
      if (!uid) return 'Sin asignar';
      const user = this.usersData.find(u => u.id === uid);
      return user ? user.full_name : 'Desconocido';
    },

    getUserColor(uid) {
      if (!uid) return '#9ca3af';
      const user = this.usersData.find(u => u.id === uid);
      return user ? user.avatar_color : '#9ca3af';
    },

    getUserByUid(uid) {
      return this.usersData.find(u => u.id === uid) || null;
    },

    // ══════════════════════════════════════════════════════════════
    // ── Lógica del Calendario
    // ══════════════════════════════════════════════════════════════

    get calMonthLabel() {
      const months = [
        'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
        'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
      ];
      return `${months[this.calMonth]} ${this.calYear}`;
    },

    get calCells() {
      const year = this.calYear;
      const month = this.calMonth;
      const firstDay = new Date(year, month, 1);
      const lastDay = new Date(year, month + 1, 0);
      const todayStr = this._formatDate(today);

      // Lunes como primer día (0=Lun, 6=Dom)
      let startDow = (firstDay.getDay() + 6) % 7;
      const cells = [];

      // Rellenar días del mes anterior
      for (let i = startDow - 1; i >= 0; i--) {
        const date = new Date(year, month, -i);
        cells.push({
          day: date.getDate(),
          date: this._formatDate(date),
          currentMonth: false,
          isToday: false
        });
      }

      // Días del mes actual
      for (let day = 1; day <= lastDay.getDate(); day++) {
        const date = new Date(year, month, day);
        const dateStr = this._formatDate(date);
        cells.push({
          day: day,
          date: dateStr,
          currentMonth: true,
          isToday: dateStr === todayStr
        });
      }

      // Rellenar días del mes siguiente
      const remaining = cells.length % 7 === 0 ? 0 : 7 - (cells.length % 7);
      for (let day = 1; day <= remaining; day++) {
        const date = new Date(year, month + 1, day);
        cells.push({
          day: date.getDate(),
          date: this._formatDate(date),
          currentMonth: false,
          isToday: false
        });
      }

      return cells;
    },

    getTasksForCell(cell) {
      return this.tasksData.filter(task => {
        if (!task.due_date) return false;
        if (task.due_date !== cell.date) return false;
        if (this.calFilterUser && task.assigned_to !== this.calFilterUser) {
          return false;
        }
        return true;
      });
    },

    prevMonth() {
      if (this.calMonth === 0) {
        this.calMonth = 11;
        this.calYear--;
      } else {
        this.calMonth--;
      }
    },

    nextMonth() {
      if (this.calMonth === 11) {
        this.calMonth = 0;
        this.calYear++;
      } else {
        this.calMonth++;
      }
    },

    openDayDetail(cell) {
      const shortMonths = [
        'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
        'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'
      ];
      const [year, month, day] = cell.date.split('-');
      this.dayDetailLabel = `${parseInt(day)} ${shortMonths[parseInt(month) - 1]} ${year}`;
      this.dayDetailTasks = this.getTasksForCell(cell);
      this.dayDetailOpen = true;
    },

    // ══════════════════════════════════════════════════════════════
    // ── Utilidades Privadas
    // ══════════════════════════════════════════════════════════════

    _formatDate(date) {
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      return `${year}-${month}-${day}`;
    }
  };
}
