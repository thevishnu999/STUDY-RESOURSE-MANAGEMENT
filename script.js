// Auto-submit the subject filter when changed
const subjectSelect = document.getElementById('subject');
if (subjectSelect) {
  subjectSelect.addEventListener('change', () => {
    const form = document.getElementById('subject-filter');
    if (form) {
      form.submit();
    }
  });
}

// Confirm deletion before sending the POST request
function confirmDelete() {
  return window.confirm('Delete this resource?');
}

// Optional: focus the first input on the add form for quicker entry
const firstField = document.querySelector('form input');
if (firstField) {
  firstField.focus();
}
