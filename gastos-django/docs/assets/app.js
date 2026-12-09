"use strict";
/* Versão estática do Gastos para o GitHub Pages.
   Espelha o domínio do Django: Categoria, Lancamento (abstrata) -> Despesa/Receita,
   Orcamento, Repositorio (persistência em localStorage), Resumo e Exportador. */

const NOMES_MES = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"];
const brl = v => (v < 0 ? "-R$ " : "R$ ") + Math.abs(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dataBr = iso => iso.split("-").reverse().join("/");
const hojeIso = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
const pctBarra = p => Math.min(p, 100);

class ValidacaoError extends Error {}

/* ---------- domínio ---------- */
class Lancamento {                       // classe abstrata
  constructor(d) {
    if (new.target === Lancamento) throw new TypeError("Lancamento é abstrata");
    const { tipo, ...resto } = d;          // o tipo vem da subclasse (polimorfismo)
    Object.assign(this, resto);
    this.valor = Number(this.valor);
  }
  get sinal() { throw new Error("Subclasse deve implementar sinal"); }
  get tipo() { throw new Error("Subclasse deve implementar tipo"); }
  get rotulo() { throw new Error("Subclasse deve implementar rótulo"); }
  get valorAssinado() { return this.valor * this.sinal; }
  validar(repo) {
    if (!this.descricao || !this.descricao.trim()) throw new ValidacaoError("Informe uma descrição.");
    if (!(this.valor > 0)) throw new ValidacaoError("O valor deve ser maior que zero.");
    if (!/^\d{4}-\d{2}-\d{2}$/.test(this.data || "")) throw new ValidacaoError("Informe uma data válida.");
    const cat = repo.categoria(this.categoriaId);
    if (!cat || cat.tipo !== this.tipo) throw new ValidacaoError(`Escolha uma categoria de ${this.rotulo.toLowerCase()}.`);
  }
}
class Despesa extends Lancamento { get sinal() { return -1; } get tipo() { return "despesa"; } get rotulo() { return "Despesa"; } }
class Receita extends Lancamento { get sinal() { return 1; }  get tipo() { return "receita"; } get rotulo() { return "Receita"; } }
const fabricar = d => (d.tipo === "receita" ? new Receita(d) : new Despesa(d));

class Orcamento {
  constructor(d, repo) { Object.assign(this, d); this.limite = Number(this.limite); this.repo = repo; }
  get gasto() {
    const pref = `${this.ano}-${String(this.mes).padStart(2, "0")}`;
    return this.repo.lancamentos().filter(l => l.tipo === "despesa" && l.categoriaId === this.categoriaId && l.data.startsWith(pref))
      .reduce((s, l) => s + l.valor, 0);
  }
  get percentual() { return Math.floor((this.gasto / this.limite) * 100); }
  get status() { const p = this.percentual; return p > 100 ? "estourado" : p >= 80 ? "atencao" : "ok"; }
  get restante() { return this.limite - this.gasto; }
}

class Resumo {
  constructor(lancs, prefixoMes) { this.itens = lancs.filter(l => l.data.startsWith(prefixoMes)); }
  soma(tipo) { return this.itens.filter(l => l.tipo === tipo).reduce((s, l) => s + l.valor, 0); }
  get receitas() { return this.soma("receita"); }
  get despesas() { return this.soma("despesa"); }
  get saldo() { return this.receitas - this.despesas; }
  get qtdDespesas() { return this.itens.filter(l => l.tipo === "despesa").length; }
  get media() { return this.qtdDespesas ? this.despesas / this.qtdDespesas : 0; }
  get percentualGasto() { return this.receitas ? Math.floor((this.despesas / this.receitas) * 100) : 0; }
  porCategoria(repo) {
    const mapa = new Map();
    this.itens.filter(l => l.tipo === "despesa").forEach(l => mapa.set(l.categoriaId, (mapa.get(l.categoriaId) || 0) + l.valor));
    const total = this.despesas;
    return [...mapa].map(([id, valor]) => ({ cat: repo.categoria(id), total: valor, pct: total ? Math.floor(valor / total * 100) : 0 }))
      .sort((a, b) => b.total - a.total);
  }
}

/* ---------- persistência (localStorage) ---------- */
class Repositorio {
  constructor(chave) { this.chave = chave; this.dados = this.carregar(); }
  carregar() {
    try { const bruto = localStorage.getItem(this.chave); if (bruto) return JSON.parse(bruto); } catch (e) { /* storage indisponível */ }
    return this.exemplo();
  }
  salvar() { try { localStorage.setItem(this.chave, JSON.stringify(this.dados)); } catch (e) { /* modo privado */ } }
  proximoId() { return this.dados.seq++; }
  exemplo() {
    const base = { seq: 1, categorias: [], lancamentos: [], orcamentos: [] };
    const cats = [["Alimentação","despesa","#D1495B"],["Transporte","despesa","#EDAE49"],["Moradia","despesa","#0E5A64"],["Lazer","despesa","#7B5EA7"],
      ["Saúde","despesa","#2E8B57"],["Educação","despesa","#3D7EA6"],["Outros","despesa","#6B7A86"],["Salário","receita","#2E8B57"],["Extras","receita","#3D7EA6"]];
    cats.forEach(([nome, tipo, cor]) => base.categorias.push({ id: base.seq++, nome, tipo, cor }));
    const id = n => base.categorias.find(c => c.nome === n).id;
    const hoje = new Date(), pref = `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, "0")}`;
    [["Salário","receita","Salário",4200,1],["Mercado","despesa","Alimentação",386.9,3],["Almoço","despesa","Alimentação",35,5],["Aluguel","despesa","Moradia",1100,5],
     ["Ônibus","despesa","Transporte",120,6],["Cinema","despesa","Lazer",58,8],["Farmácia","despesa","Saúde",74.5,9]]
      .forEach(([descricao, tipo, cat, valor, dia]) => base.lancamentos.push({ id: base.seq++, descricao, tipo, categoriaId: id(cat), valor, data: `${pref}-${String(dia).padStart(2, "0")}`, observacao: "" }));
    base.orcamentos.push({ id: base.seq++, categoriaId: id("Alimentação"), ano: hoje.getFullYear(), mes: hoje.getMonth() + 1, limite: 500 });
    return base;
  }
  restaurar() { this.dados = this.exemplo(); this.salvar(); }
  categoria(id) { return this.dados.categorias.find(c => c.id === Number(id)); }
  categorias(tipo) { return this.dados.categorias.filter(c => !tipo || c.tipo === tipo).sort((a, b) => a.tipo.localeCompare(b.tipo) || a.nome.localeCompare(b.nome)); }
  lancamentos() { return this.dados.lancamentos.map(fabricar).sort((a, b) => b.data.localeCompare(a.data) || b.id - a.id); }
  orcamentos() { return this.dados.orcamentos.map(o => new Orcamento(o, this)); }

  salvarLancamento(d) {
    const l = fabricar(d); l.validar(this);
    const plano = { id: d.id || this.proximoId(), tipo: l.tipo, descricao: l.descricao.trim(), valor: l.valor, categoriaId: Number(l.categoriaId), data: l.data, observacao: l.observacao || "" };
    const i = this.dados.lancamentos.findIndex(x => x.id === plano.id);
    i >= 0 ? (this.dados.lancamentos[i] = plano) : this.dados.lancamentos.push(plano);
    this.salvar();
  }
  excluirLancamento(id) { this.dados.lancamentos = this.dados.lancamentos.filter(l => l.id !== id); this.salvar(); }

  salvarCategoria(d) {
    if (!d.nome || !d.nome.trim()) throw new ValidacaoError("Informe um nome.");
    if (this.dados.categorias.some(c => c.id !== d.id && c.tipo === d.tipo && c.nome.toLowerCase() === d.nome.trim().toLowerCase()))
      throw new ValidacaoError("Você já tem uma categoria com esse nome e tipo.");
    const plano = { id: d.id || this.proximoId(), nome: d.nome.trim(), tipo: d.tipo, cor: d.cor };
    const i = this.dados.categorias.findIndex(c => c.id === plano.id);
    i >= 0 ? (this.dados.categorias[i] = plano) : this.dados.categorias.push(plano);
    this.salvar();
  }
  excluirCategoria(id) {
    if (this.dados.lancamentos.some(l => l.categoriaId === id)) throw new ValidacaoError("Essa categoria tem lançamentos. Mova ou exclua os lançamentos antes de removê-la.");
    this.dados.categorias = this.dados.categorias.filter(c => c.id !== id);
    this.dados.orcamentos = this.dados.orcamentos.filter(o => o.categoriaId !== id);
    this.salvar();
  }

  salvarOrcamento(d) {
    const limite = Number(d.limite);
    if (!(limite > 0)) throw new ValidacaoError("O limite deve ser maior que zero.");
    if (this.dados.orcamentos.some(o => o.id !== d.id && o.categoriaId === d.categoriaId && o.ano === d.ano && o.mes === d.mes))
      throw new ValidacaoError("Já existe um orçamento dessa categoria para esse mês.");
    const plano = { id: d.id || this.proximoId(), categoriaId: d.categoriaId, ano: d.ano, mes: d.mes, limite };
    const i = this.dados.orcamentos.findIndex(o => o.id === plano.id);
    i >= 0 ? (this.dados.orcamentos[i] = plano) : this.dados.orcamentos.push(plano);
    this.salvar();
  }
  excluirOrcamento(id) { this.dados.orcamentos = this.dados.orcamentos.filter(o => o.id !== id); this.salvar(); }
}

/* ---------- exportação (interface + implementações) ---------- */
class Exportador { gerar() { throw new Error("implementar"); } }
class ExportadorCSV extends Exportador {
  constructor() { super(); this.nome = "gastos.csv"; this.tipo = "text/csv;charset=utf-8"; }
  gerar(itens, repo) {
    const q = v => `"${String(v).replace(/"/g, '""')}"`;
    const linhas = itens.map(l => [l.rotulo, l.descricao, repo.categoria(l.categoriaId).nome, l.valor.toFixed(2), l.data, l.observacao].map(q).join(","));
    return ["tipo,descricao,categoria,valor,data,observacao", ...linhas].join("\n");
  }
}
class ExportadorJSON extends Exportador {
  constructor() { super(); this.nome = "gastos.json"; this.tipo = "application/json"; }
  gerar(itens, repo) {
    return JSON.stringify(itens.map(l => ({ tipo: l.rotulo, descricao: l.descricao, categoria: repo.categoria(l.categoriaId).nome, valor: l.valor.toFixed(2), data: l.data, observacao: l.observacao })), null, 2);
  }
}

/* ---------- interface ---------- */
const repo = new Repositorio("gastos.v1");
const estado = { rota: "painel", mes: hojeIso().slice(0, 7), filtro: { tipo: "", cat: "", ini: "", fim: "", busca: "" }, graficos: [] };
const app = document.getElementById("app"), dlg = document.getElementById("dlg"), dlgForm = document.getElementById("dlg-form");

const deslocarMes = (m, d) => { let [a, n] = m.split("-").map(Number); n += d; if (n < 1) { n = 12; a--; } if (n > 12) { n = 1; a++; } return `${a}-${String(n).padStart(2, "0")}`; };
const opcoes = (lista, sel, vazio) => (vazio ? `<option value="">${vazio}</option>` : "") + lista.map(c => `<option value="${c.id}" ${String(c.id) === String(sel) ? "selected" : ""}>${esc(c.nome)}</option>`).join("");
const barra = (o, grossa) => `<div class="barra ${grossa ? "grossa" : ""}"><span class="preench ${o.status}" style="width:${pctBarra(o.percentual)}%"></span></div>`;

function linhaLanc(l, acoes) {
  const c = repo.categoria(l.categoriaId);
  return `<li class="linha"><span class="bolinha" style="background:${c.cor}"></span>
    <span class="grande">${esc(l.descricao)}<small>${esc(c.nome)} · ${dataBr(l.data)}</small></span>
    <span class="valor ${l.tipo}">${brl(l.valorAssinado)}</span>
    ${acoes ? `<span class="acoes-linha"><button class="link-acao" data-acao="editar-lanc" data-id="${l.id}">Editar</button><button class="link-acao" data-acao="excluir-lanc" data-id="${l.id}">Excluir</button></span>` : ""}</li>`;
}

function telaPainel() {
  const resumo = new Resumo(repo.lancamentos(), estado.mes), [a, m] = estado.mes.split("-").map(Number);
  const porCat = resumo.porCategoria(repo);
  const orcs = repo.orcamentos().filter(o => o.ano === a && o.mes === m);
  const pg = resumo.percentualGasto, stat = pg > 100 ? "estourado" : pg >= 80 ? "atencao" : "ok";
  app.innerHTML = `
  <header class="topo"><h1>${NOMES_MES[m - 1][0].toUpperCase() + NOMES_MES[m - 1].slice(1)} de ${a}</h1>
    <div class="acoes"><button class="botao-sec" data-acao="mes" data-delta="-1">Anterior</button><button class="botao-sec" data-acao="mes" data-delta="1">Próximo</button>
    <button class="botao" data-acao="nova-lanc" data-tipo="despesa">Nova despesa</button></div></header>
  <section class="saldo"><p class="saldo-rotulo">Saldo do mês</p>
    <p class="saldo-valor ${resumo.saldo < 0 ? "negativo" : ""}">${brl(resumo.saldo)}</p>
    <div class="barra grossa"><span class="preench ${stat}" style="width:${pctBarra(pg)}%"></span></div>
    <p class="detalhe">${resumo.receitas ? `Você já gastou ${pg}% da renda do mês.` : "Registre uma receita para ver quanto da renda já foi gasta."}</p>
    <dl class="numeros"><div><dt>Receitas</dt><dd class="receita">${brl(resumo.receitas)}</dd></div><div><dt>Despesas</dt><dd class="despesa">${brl(resumo.despesas)}</dd></div>
    <div><dt>Média por despesa</dt><dd>${brl(resumo.media)}</dd></div><div><dt>Qtd. de despesas</dt><dd>${resumo.qtdDespesas}</dd></div></dl></section>
  <div class="duas-colunas"><section><h2>Para onde foi o dinheiro</h2>
    ${porCat.length ? `<canvas id="g1" height="220" role="img" aria-label="Despesas por categoria"></canvas><ul class="lista compacta">${porCat.map(c => `<li class="linha"><span class="bolinha" style="background:${c.cat.cor}"></span><span class="grande">${esc(c.cat.nome)}</span><span>${c.pct}%</span><span class="valor">${brl(c.total)}</span></li>`).join("")}</ul>` : `<p class="vazio">Sem despesas neste mês.</p>`}</section>
    <section><h2>Últimos 6 meses</h2><canvas id="g2" height="220" role="img" aria-label="Receitas e despesas por mês"></canvas>
    <h2>Orçamentos do mês</h2>${orcs.length ? orcs.map(o => `<div class="orc"><p class="linha-topo"><span>${esc(repo.categoria(o.categoriaId).nome)}</span><span class="detalhe">${brl(o.gasto)} / ${brl(o.limite)}</span></p>${barra(o)}</div>`).join("") : `<p class="vazio">Nenhum orçamento para este mês.</p>`}</section></div>
  <section><h2>Movimentações recentes</h2><ul class="lista">${resumo.itens.sort((x, y) => y.data.localeCompare(x.data)).slice(0, 6).map(l => linhaLanc(l, false)).join("") || `<li class="vazio">Nenhuma movimentação neste mês.</li>`}</ul></section>`;
  desenharGraficos(porCat, a, m);
}

function desenharGraficos(porCat, a, m) {
  estado.graficos.forEach(g => g.destroy()); estado.graficos = [];
  if (typeof Chart === "undefined") return;
  const fmt = v => brl(Number(v));
  const g1 = document.getElementById("g1");
  if (g1) estado.graficos.push(new Chart(g1, { type: "doughnut", data: { labels: porCat.map(c => c.cat.nome), datasets: [{ data: porCat.map(c => c.total), backgroundColor: porCat.map(c => c.cat.cor), borderWidth: 0 }] },
    options: { cutout: "62%", plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => `${c.label}: ${fmt(c.parsed)}` } } } } }));
  const todos = repo.lancamentos(), rot = [], rec = [], des = []; let ref = `${a}-${String(m).padStart(2, "0")}`;
  const meses = []; for (let i = 0; i < 6; i++) { meses.unshift(ref); ref = deslocarMes(ref, -1); }
  meses.forEach(p => { const r = new Resumo(todos, p); rot.push(p.split("-").reverse().join("/")); rec.push(r.receitas); des.push(r.despesas); });
  estado.graficos.push(new Chart(document.getElementById("g2"), { type: "bar", data: { labels: rot, datasets: [{ label: "Receitas", data: rec, backgroundColor: "#2E8B57" }, { label: "Despesas", data: des, backgroundColor: "#D1495B" }] },
    options: { scales: { y: { beginAtZero: true, ticks: { callback: fmt } } }, plugins: { tooltip: { callbacks: { label: c => `${c.dataset.label}: ${fmt(c.parsed.y)}` } } } } }));
}

function itensFiltrados() {
  const f = estado.filtro;
  return repo.lancamentos().filter(l => (!f.tipo || l.tipo === f.tipo) && (!f.cat || String(l.categoriaId) === f.cat) && (!f.ini || l.data >= f.ini) && (!f.fim || l.data <= f.fim) && (!f.busca || l.descricao.toLowerCase().includes(f.busca.toLowerCase())));
}

function telaLancamentos() {
  const f = estado.filtro, itens = itensFiltrados();
  const tr = itens.filter(l => l.tipo === "receita").reduce((s, l) => s + l.valor, 0), td = itens.filter(l => l.tipo === "despesa").reduce((s, l) => s + l.valor, 0);
  app.innerHTML = `<header class="topo"><h1>Lançamentos</h1><div class="acoes"><button class="botao" data-acao="nova-lanc" data-tipo="despesa">Nova despesa</button><button class="botao-sec" data-acao="nova-lanc" data-tipo="receita">Nova receita</button></div></header>
  <form class="filtros" id="filtros"><div><label for="f-tipo">Tipo</label><select id="f-tipo" name="tipo"><option value="">Despesas e receitas</option><option value="despesa" ${f.tipo === "despesa" ? "selected" : ""}>Só despesas</option><option value="receita" ${f.tipo === "receita" ? "selected" : ""}>Só receitas</option></select></div>
  <div><label for="f-cat">Categoria</label><select id="f-cat" name="cat">${opcoes(repo.categorias(), f.cat, "Todas as categorias")}</select></div>
  <div><label for="f-ini">De</label><input type="date" id="f-ini" name="ini" value="${f.ini}"></div><div><label for="f-fim">Até</label><input type="date" id="f-fim" name="fim" value="${f.fim}"></div>
  <div><label for="f-busca">Buscar</label><input id="f-busca" name="busca" placeholder="Descrição" value="${esc(f.busca)}"></div>
  <div class="acoes"><button class="botao" type="submit">Filtrar</button><button class="botao-sec" type="button" data-acao="limpar">Limpar</button></div></form>
  <p class="totais"><span class="receita">Receitas ${brl(tr)}</span><span class="despesa">Despesas ${brl(td)}</span><span class="exporta">Exportar: <button class="link-acao" data-acao="exportar" data-formato="csv">CSV</button> · <button class="link-acao" data-acao="exportar" data-formato="json">JSON</button></span></p>
  <ul class="lista">${itens.map(l => linhaLanc(l, true)).join("") || `<li class="vazio">Nada encontrado. Registre uma despesa ou ajuste os filtros.</li>`}</ul>`;
  const form = document.getElementById("filtros");
  form.addEventListener("submit", e => {
    e.preventDefault(); const d = new FormData(form), ini = d.get("ini"), fim = d.get("fim");
    if (ini && fim && ini > fim) { alert("A data inicial não pode ser depois da data final."); return; }
    estado.filtro = { tipo: d.get("tipo"), cat: d.get("cat"), ini, fim, busca: d.get("busca") }; telaLancamentos();
  });
}

function telaOrcamentos() {
  const orcs = repo.orcamentos().sort((x, y) => y.ano - x.ano || y.mes - x.mes);
  app.innerHTML = `<header class="topo"><h1>Orçamentos</h1><button class="botao" data-acao="novo-orc">Novo orçamento</button></header>
  <p class="sub">Defina quanto pretende gastar por categoria em cada mês. Avisamos quando passar de 80%.</p>
  <ul class="lista">${orcs.map(o => `<li class="linha coluna"><div class="linha-topo"><span class="grande">${esc(repo.categoria(o.categoriaId).nome)} <small>${NOMES_MES[o.mes - 1]} de ${o.ano}</small></span>
    <span class="acoes-linha"><button class="link-acao" data-acao="editar-orc" data-id="${o.id}">Editar</button><button class="link-acao" data-acao="excluir-orc" data-id="${o.id}">Excluir</button></span></div>${barra(o)}
    <p class="detalhe">${brl(o.gasto)} de ${brl(o.limite)} (${o.percentual}%) · ${o.status === "estourado" ? "passou " + brl(-o.restante) : "restam " + brl(o.restante)}</p></li>`).join("") || `<li class="vazio">Nenhum orçamento definido. Comece pela categoria em que você mais gasta.</li>`}</ul>`;
}

function telaCategorias() {
  app.innerHTML = `<header class="topo"><h1>Categorias</h1><button class="botao" data-acao="nova-cat">Nova categoria</button></header>
  <ul class="lista">${repo.categorias().map(c => `<li class="linha"><span class="bolinha" style="background:${c.cor}"></span><span class="grande">${esc(c.nome)}</span><span class="etiqueta etiqueta-${c.tipo}">${c.tipo === "receita" ? "Receita" : "Despesa"}</span>
    <span class="acoes-linha"><button class="link-acao" data-acao="editar-cat" data-id="${c.id}">Editar</button><button class="link-acao" data-acao="excluir-cat" data-id="${c.id}">Excluir</button></span></li>`).join("") || `<li class="vazio">Nenhuma categoria ainda.</li>`}</ul>`;
}

const ROTAS = { painel: telaPainel, lancamentos: telaLancamentos, orcamentos: telaOrcamentos, categorias: telaCategorias };
function ir(rota) {
  estado.rota = rota; location.hash = rota; ROTAS[rota]();
  document.querySelectorAll(".nav-item").forEach(b => {
    if (b.dataset.rota === rota) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
}

/* ---------- diálogo de formulários ---------- */
function abrirForm({ titulo, campos, aoSalvar }) {
  dlgForm.innerHTML = `<h1>${titulo}</h1>${campos}<p class="erro-form" id="erro" role="alert"></p><div class="acoes"><button class="botao" value="ok" type="submit">Salvar</button><button class="botao-sec" type="button" id="cancelar">Cancelar</button></div>`;
  document.getElementById("cancelar").onclick = () => dlg.close();
  dlgForm.onsubmit = e => {
    e.preventDefault();
    try { aoSalvar(Object.fromEntries(new FormData(dlgForm))); dlg.close(); ir(estado.rota); }
    catch (err) { if (err instanceof ValidacaoError) document.getElementById("erro").textContent = err.message; else throw err; }
  };
  dlg.showModal();
}
const campo = (rot, nome, html) => `<div><label for="c-${nome}">${rot}</label>${html}</div>`;

function formLanc(tipo, existente) {
  const l = existente || { tipo, descricao: "", valor: "", categoriaId: "", data: hojeIso(), observacao: "" }, rotulo = l.tipo === "receita" ? "receita" : "despesa";
  abrirForm({ titulo: `${existente ? "Editar" : "Nova"} ${rotulo}`, aoSalvar: d => repo.salvarLancamento({ id: existente?.id, tipo: l.tipo, descricao: d.descricao, valor: d.valor, categoriaId: Number(d.categoria), data: d.data, observacao: d.observacao }),
    campos: campo("Descrição", "descricao", `<input id="c-descricao" name="descricao" maxlength="120" value="${esc(l.descricao)}" required>`) + campo("Valor", "valor", `<input id="c-valor" name="valor" type="number" step="0.01" min="0.01" value="${l.valor}" required>`)
      + campo("Categoria", "categoria", `<select id="c-categoria" name="categoria">${opcoes(repo.categorias(l.tipo), l.categoriaId)}</select>`) + campo("Data", "data", `<input id="c-data" name="data" type="date" value="${l.data}" required>`)
      + campo("Observação", "observacao", `<textarea id="c-observacao" name="observacao" rows="2">${esc(l.observacao)}</textarea>`) });
}
function formCategoria(existente) {
  const c = existente || { nome: "", tipo: "despesa", cor: "#0E5A64" };
  abrirForm({ titulo: `${existente ? "Editar" : "Nova"} categoria`, aoSalvar: d => repo.salvarCategoria({ id: existente?.id, nome: d.nome, tipo: d.tipo, cor: d.cor }),
    campos: campo("Nome", "nome", `<input id="c-nome" name="nome" maxlength="60" value="${esc(c.nome)}" required>`) + campo("Tipo", "tipo", `<select id="c-tipo" name="tipo"><option value="despesa" ${c.tipo === "despesa" ? "selected" : ""}>Despesa</option><option value="receita" ${c.tipo === "receita" ? "selected" : ""}>Receita</option></select>`) + campo("Cor", "cor", `<input id="c-cor" name="cor" type="color" value="${c.cor}">`) });
}
function formOrcamento(existente) {
  const [a, m] = estado.mes.split("-").map(Number), o = existente || { categoriaId: "", mes: m, ano: a, limite: "" };
  abrirForm({ titulo: `${existente ? "Editar" : "Novo"} orçamento`, aoSalvar: d => repo.salvarOrcamento({ id: existente?.id, categoriaId: Number(d.categoria), mes: Number(d.mes), ano: Number(d.ano), limite: d.limite }),
    campos: campo("Categoria", "categoria", `<select id="c-categoria" name="categoria">${opcoes(repo.categorias("despesa"), o.categoriaId)}</select>`)
      + campo("Mês", "mes", `<select id="c-mes" name="mes">${NOMES_MES.map((n, i) => `<option value="${i + 1}" ${i + 1 === o.mes ? "selected" : ""}>${n[0].toUpperCase() + n.slice(1)}</option>`).join("")}</select>`)
      + campo("Ano", "ano", `<input id="c-ano" name="ano" type="number" min="2000" max="2100" value="${o.ano}" required>`) + campo("Limite (R$)", "limite", `<input id="c-limite" name="limite" type="number" step="0.01" min="0.01" value="${o.limite}" required>`) });
}

/* ---------- eventos ---------- */
function baixar(formato) {
  const exp = formato === "csv" ? new ExportadorCSV() : new ExportadorJSON();
  const url = URL.createObjectURL(new Blob([exp.gerar(itensFiltrados(), repo)], { type: exp.tipo }));
  const a = Object.assign(document.createElement("a"), { href: url, download: exp.nome }); a.click(); URL.revokeObjectURL(url);
}
function confirmar(msg, fn) { if (confirm(msg)) { try { fn(); ir(estado.rota); } catch (e) { if (e instanceof ValidacaoError) alert(e.message); else throw e; } } }

document.addEventListener("click", e => {
  const nav = e.target.closest("[data-rota]"); if (nav) return ir(nav.dataset.rota);
  if (e.target.id === "btn-resetar") return confirmar("Apagar seus dados e voltar ao exemplo?", () => repo.restaurar());
  const b = e.target.closest("[data-acao]"); if (!b) return;
  const id = Number(b.dataset.id), acao = b.dataset.acao;
  if (acao === "mes") { estado.mes = deslocarMes(estado.mes, Number(b.dataset.delta)); ir("painel"); }
  else if (acao === "nova-lanc") formLanc(b.dataset.tipo);
  else if (acao === "editar-lanc") formLanc(null, repo.lancamentos().find(l => l.id === id));
  else if (acao === "excluir-lanc") confirmar("Excluir este lançamento? Essa ação não pode ser desfeita.", () => repo.excluirLancamento(id));
  else if (acao === "nova-cat") formCategoria();
  else if (acao === "editar-cat") formCategoria(repo.categoria(id));
  else if (acao === "excluir-cat") confirmar("Excluir esta categoria?", () => repo.excluirCategoria(id));
  else if (acao === "novo-orc") formOrcamento();
  else if (acao === "editar-orc") formOrcamento(repo.orcamentos().find(o => o.id === id));
  else if (acao === "excluir-orc") confirmar("Excluir este orçamento?", () => repo.excluirOrcamento(id));
  else if (acao === "exportar") baixar(b.dataset.formato);
  else if (acao === "limpar") { estado.filtro = { tipo: "", cat: "", ini: "", fim: "", busca: "" }; telaLancamentos(); }
});

ir(ROTAS[location.hash.slice(1)] ? location.hash.slice(1) : "painel");
