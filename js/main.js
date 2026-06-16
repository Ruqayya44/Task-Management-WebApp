// Auto-dismiss flash messages after 4 seconds
document.addEventListener('DOMContentLoaded', () => {
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.4s';
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 400);
    }, 4000);
  });

  // Highlight overdue due-date inputs
  const dueDateInput = document.getElementById('due_date');
  if (dueDateInput) {
    dueDateInput.addEventListener('change', () => {
      const selected = new Date(dueDateInput.value);
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      if (selected < today) {
        dueDateInput.style.borderColor = '#ef4444';
      } else {
        dueDateInput.style.borderColor = '';
      }
    });
  }
});
