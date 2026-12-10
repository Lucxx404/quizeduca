document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("quiz-form");
  if (!form) return;
  const radios = [...form.querySelectorAll('input[type="radio"]')];
  const questions = [...new Set(radios.map(r => r.name))];
  const bar = document.getElementById("progress");
  const label = document.getElementById("progress-label");
  function update() {
    const answered = questions.filter(name => form.querySelector(`input[name="${name}"]:checked`)).length;
    const pct = questions.length ? answered / questions.length * 100 : 0;
    bar.style.width = `${pct}%`;
    label.textContent = `${answered} de ${questions.length} respondidas`;
  }
  radios.forEach(r => r.addEventListener("change", update));
  update();
});
