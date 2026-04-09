const dashboard = document.querySelector("[data-dashboard]");
const historyTable = document.querySelector("[data-history-table]");
const editForm = document.querySelector("[data-edit-form]");

let readingsChart;

const formatDate = (value) => {
  if (!value) return "--";
  const parsed = new Date(value.replace(" ", "T"));
  if (Number.isNaN(parsed.getTime())) return value;
  return new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(parsed);
};

const renderStats = (stats) => {
  const total = document.querySelector("[data-stat-total]");
  const temp = document.querySelector("[data-stat-temp]");
  const humidity = document.querySelector("[data-stat-umidade]");
  const pressure = document.querySelector("[data-stat-pressao]");

  if (total) total.textContent = stats.total;
  if (temp) {
    temp.textContent = `${stats.temperatura.media ?? "--"} °C`;
    temp.nextElementSibling.textContent = `Min ${stats.temperatura.min ?? "--"} °C | Max ${stats.temperatura.max ?? "--"} °C`;
  }
  if (humidity) {
    humidity.textContent = `${stats.umidade.media ?? "--"} %`;
    humidity.nextElementSibling.textContent = `Min ${stats.umidade.min ?? "--"} % | Max ${stats.umidade.max ?? "--"} %`;
  }
  if (pressure) {
    pressure.textContent = `${stats.pressao.media ?? "--"} hPa`;
  }
};

const renderRecentReadings = (leituras) => {
  const list = document.querySelector("[data-reading-list]");
  if (!list) return;

  list.innerHTML = leituras
    .map(
      (leitura) => `
        <a class="reading-item" href="/leituras/${leitura.id}">
          <div>
            <strong>${leitura.temperatura} °C</strong>
            <span>${leitura.umidade} % UR</span>
          </div>
          <div>
            <small>${leitura.localizacao}</small>
            <small>${formatDate(leitura.timestamp)}</small>
          </div>
        </a>
      `
    )
    .join("");
};

const renderChart = (serieTemporal) => {
  const canvas = document.getElementById("leituras-chart");
  if (!canvas || typeof Chart === "undefined") return;

  const labels = serieTemporal.map((item) => formatDate(item.timestamp));
  const temperatures = serieTemporal.map((item) => item.temperatura);
  const humidity = serieTemporal.map((item) => item.umidade);

  if (readingsChart) {
    readingsChart.data.labels = labels;
    readingsChart.data.datasets[0].data = temperatures;
    readingsChart.data.datasets[1].data = humidity;
    readingsChart.update();
    return;
  }

  readingsChart = new Chart(canvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Temperatura (°C)",
          data: temperatures,
          borderColor: "#ff6b35",
          backgroundColor: "rgba(255, 107, 53, 0.15)",
          tension: 0.35,
          fill: true,
        },
        {
          label: "Umidade (%)",
          data: humidity,
          borderColor: "#1f6feb",
          backgroundColor: "rgba(31, 111, 235, 0.1)",
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            color: "#dce7f3",
          },
        },
      },
      scales: {
        x: {
          ticks: { color: "#98afc7" },
          grid: { color: "rgba(152, 175, 199, 0.12)" },
        },
        y: {
          ticks: { color: "#98afc7" },
          grid: { color: "rgba(152, 175, 199, 0.12)" },
        },
      },
    },
  });
};

const refreshDashboard = async () => {
  if (!dashboard) return;

  const endpoint = dashboard.dataset.endpoint;
  try {
    const response = await fetch(endpoint);
    const payload = await response.json();
    renderStats(payload.estatisticas);
    renderRecentReadings(payload.leituras);
    renderChart(payload.serie_temporal);

    const label = document.getElementById("ultima-atualizacao");
    if (label) {
      label.textContent = `Atualizado em ${new Intl.DateTimeFormat("pt-BR", {
        dateStyle: "short",
        timeStyle: "medium",
      }).format(new Date())}.`;
    }
  } catch (error) {
    console.error("Nao foi possivel atualizar o dashboard.", error);
  }
};

const initDashboard = () => {
  window.setInterval(refreshDashboard, 20000);
};

const initHistoryTable = () => {
  historyTable.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-delete-id]");
    if (!button) return;

    const id = button.dataset.deleteId;
    const confirmed = window.confirm(`Deseja realmente excluir a leitura #${id}?`);
    if (!confirmed) return;

    try {
      const response = await fetch(`/leituras/${id}?formato=json`, {
        method: "DELETE",
      });
      if (!response.ok) {
        throw new Error("Falha ao excluir a leitura.");
      }

      const row = button.closest("tr");
      if (row) row.remove();
    } catch (error) {
      window.alert("Nao foi possivel excluir a leitura.");
      console.error(error);
    }
  });
};

const initEditForm = () => {
  const feedback = document.querySelector("[data-form-feedback]");

  editForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(editForm);
    const payload = Object.fromEntries(formData.entries());

    try {
      const response = await fetch(`${editForm.action}?formato=json`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const result = await response.json();
      if (!response.ok) {
        throw new Error(result.erro || "Nao foi possivel atualizar.");
      }

      if (feedback) {
        feedback.textContent = "Leitura atualizada com sucesso. Redirecionando...";
      }

      window.setTimeout(() => {
        window.location.href = editForm.dataset.redirect;
      }, 900);
    } catch (error) {
      if (feedback) {
        feedback.textContent = error.message;
      }
    }
  });
};

if (dashboard) {
  refreshDashboard().then(initDashboard);
}

if (historyTable) {
  initHistoryTable();
}

if (editForm) {
  initEditForm();
}
