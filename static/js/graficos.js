(function () {
  if (typeof Chart === "undefined") return;
  var brl = function (v) { return "R$ " + Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2 }); };
  var lerJson = function (id) { var el = document.getElementById(id); return el ? JSON.parse(el.textContent) : null; };

  var cat = lerJson("dados-categorias");
  var elCat = document.getElementById("graf-categorias");
  if (cat && elCat && cat.valores.length) {
    new Chart(elCat, {
      type: "doughnut",
      data: { labels: cat.rotulos, datasets: [{ data: cat.valores, backgroundColor: cat.cores, borderWidth: 0 }] },
      options: { cutout: "62%", plugins: { legend: { display: false }, tooltip: { callbacks: { label: function (c) { return c.label + ": " + brl(c.parsed); } } } } }
    });
  }

  var hist = lerJson("dados-historico");
  var elHist = document.getElementById("graf-historico");
  if (hist && elHist) {
    new Chart(elHist, {
      type: "bar",
      data: {
        labels: hist.map(function (h) { return h.rotulo; }),
        datasets: [
          { label: "Receitas", data: hist.map(function (h) { return h.receitas; }), backgroundColor: "#2E8B57" },
          { label: "Despesas", data: hist.map(function (h) { return h.despesas; }), backgroundColor: "#D1495B" }
        ]
      },
      options: { scales: { y: { beginAtZero: true, ticks: { callback: brl } } }, plugins: { tooltip: { callbacks: { label: function (c) { return c.dataset.label + ": " + brl(c.parsed.y); } } } } }
    });
  }
})();
