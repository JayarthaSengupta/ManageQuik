document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('input[name="user_id"]').forEach((field) => {
    field.addEventListener("input", () => {
      field.value = field.value.replace(/\D/g, "").slice(0, 6);
    });
  });
});
