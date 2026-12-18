(() => {
  const source = document.getElementById("performance-data");
  const canvas = document.getElementById("performanceChart");
  if (!source || !canvas || typeof Chart === "undefined") return;

  const rows = JSON.parse(source.textContent);
  const labels = rows.map(row => row.Date);
  const won = rows.map(row => Number(row["Rounds Won"]));
  const lost = rows.map(row => Number(row["Rounds Lost"]));

  new Chart(canvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Rounds Won",
          data: won,
          borderColor: "#a5f06b",
          backgroundColor: "rgba(165,240,107,.10)",
          pointBackgroundColor: "#a5f06b",
          pointRadius: 3,
          borderWidth: 2,
          tension: .28,
          fill: true
        },
        {
          label: "Rounds Lost",
          data: lost,
          borderColor: "#7ea6ff",
          backgroundColor: "rgba(126,166,255,.06)",
          pointBackgroundColor: "#7ea6ff",
          pointRadius: 3,
          borderWidth: 2,
          tension: .28,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: { backgroundColor: "#182332", titleColor: "#edf2f8", bodyColor: "#cbd4df", padding: 12 }
      },
      scales: {
        x: { ticks: { color: "#8996a8", maxRotation: 45, minRotation: 0 }, grid: { color: "rgba(137,150,168,.09)" } },
        y: { beginAtZero: true, ticks: { color: "#8996a8" }, grid: { color: "rgba(137,150,168,.12)" } }
      }
    }
  });
})();
