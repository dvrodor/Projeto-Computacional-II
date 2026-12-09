"""Regras de negócio e exportação, separadas das views (separação de responsabilidades)."""
import calendar
import csv
import io
import json
from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal

from django.db.models import Count, Sum

from .exceptions import FormatoNaoSuportadoError
from .models import Categoria, Despesa, Orcamento, Receita

CATEGORIAS_PADRAO = {
    Categoria.TIPO_DESPESA: [
        ("Alimentação", "#D1495B"), ("Transporte", "#EDAE49"), ("Moradia", "#0E5A64"),
        ("Lazer", "#7B5EA7"), ("Saúde", "#2E8B57"), ("Educação", "#3D7EA6"), ("Outros", "#6B7A86"),
    ],
    Categoria.TIPO_RECEITA: [("Salário", "#2E8B57"), ("Extras", "#3D7EA6")],
}


def criar_categorias_padrao(usuario):
    """Cria as categorias iniciais de um novo usuário."""
    for tipo, itens in CATEGORIAS_PADRAO.items():
        for nome, cor in itens:
            Categoria.objects.get_or_create(usuario=usuario, nome=nome, tipo=tipo, defaults={"cor": cor})


def primeiro_dia(ano: int, mes: int) -> date:
    return date(ano, mes, 1)


def ultimo_dia(ano: int, mes: int) -> date:
    return date(ano, mes, calendar.monthrange(ano, mes)[1])


class Extrato:
    """Reúne despesas e receitas filtradas em uma única lista ordenada."""

    def __init__(self, usuario, tipo="", categoria=None, inicio=None, fim=None, busca=""):
        self.usuario, self.tipo, self.categoria = usuario, tipo, categoria
        self.inicio, self.fim, self.busca = inicio, fim, busca

    def _consulta(self, modelo):
        qs = modelo.objects.filter(usuario=self.usuario).select_related("categoria")
        if self.categoria:
            qs = qs.filter(categoria=self.categoria)
        if self.inicio:
            qs = qs.filter(data__gte=self.inicio)
        if self.fim:
            qs = qs.filter(data__lte=self.fim)
        if self.busca:
            qs = qs.filter(descricao__icontains=self.busca)
        return qs

    def itens(self):
        modelos = [m for m in (Despesa, Receita) if not self.tipo or m.slug == self.tipo]
        todos = [item for m in modelos for item in self._consulta(m)]
        return sorted(todos, key=lambda x: (x.data, x.criado_em), reverse=True)


class ResumoFinanceiro:
    """Cálculos do painel: totais, saldo, média e gastos por categoria em um período."""

    def __init__(self, usuario, inicio: date, fim: date):
        self.usuario, self.inicio, self.fim = usuario, inicio, fim

    def _filtrar(self, modelo):
        return modelo.objects.filter(usuario=self.usuario, data__range=(self.inicio, self.fim))

    @property
    def total_receitas(self) -> Decimal:
        return self._filtrar(Receita).aggregate(t=Sum("valor"))["t"] or Decimal("0")

    @property
    def total_despesas(self) -> Decimal:
        return self._filtrar(Despesa).aggregate(t=Sum("valor"))["t"] or Decimal("0")

    @property
    def saldo(self) -> Decimal:
        return self.total_receitas - self.total_despesas

    @property
    def quantidade_despesas(self) -> int:
        return self._filtrar(Despesa).count()

    @property
    def media_despesas(self) -> Decimal:
        qtd = self.quantidade_despesas
        return (self.total_despesas / qtd).quantize(Decimal("0.01")) if qtd else Decimal("0")

    @property
    def percentual_gasto(self) -> int:
        """Quanto da renda do período já foi gasto (0 se não houve receita)."""
        if not self.total_receitas:
            return 0
        return int(self.total_despesas / self.total_receitas * 100)

    def despesas_por_categoria(self):
        linhas = (
            self._filtrar(Despesa)
            .values("categoria__nome", "categoria__cor")
            .annotate(total=Sum("valor"), qtd=Count("id"))
            .order_by("-total")
        )
        total = self.total_despesas
        return [
            {"nome": l["categoria__nome"], "cor": l["categoria__cor"], "total": l["total"], "qtd": l["qtd"],
             "percentual": int(l["total"] / total * 100) if total else 0}
            for l in linhas
        ]


def historico_mensal(usuario, ano: int, mes: int, meses: int = 6):
    """Receitas e despesas dos últimos ``meses`` meses terminando em ano/mes."""
    saida = []
    for i in range(meses - 1, -1, -1):
        m, a = mes - i, ano
        while m < 1:
            m, a = m + 12, a - 1
        r = ResumoFinanceiro(usuario, primeiro_dia(a, m), ultimo_dia(a, m))
        saida.append({"rotulo": f"{m:02d}/{a}", "receitas": float(r.total_receitas), "despesas": float(r.total_despesas)})
    return saida


def orcamentos_do_mes(usuario, ano: int, mes: int):
    return list(Orcamento.objects.filter(usuario=usuario, ano=ano, mes=mes).select_related("categoria"))


# ---------------------------------------------------------------- exportação
class Exportador(ABC):
    """Interface de exportação: cada formato implementa ``gerar``."""

    extensao = ""
    content_type = ""

    @abstractmethod
    def gerar(self, lancamentos) -> str:
        ...

    @staticmethod
    def _linha(l):
        return {
            "tipo": l.rotulo, "descricao": l.descricao, "categoria": l.categoria.nome,
            "valor": str(l.valor), "data": l.data.isoformat(), "observacao": l.observacao,
        }


class ExportadorCSV(Exportador):
    extensao, content_type = "csv", "text/csv; charset=utf-8"

    def gerar(self, lancamentos) -> str:
        saida = io.StringIO()
        campos = ["tipo", "descricao", "categoria", "valor", "data", "observacao"]
        escritor = csv.DictWriter(saida, fieldnames=campos)
        escritor.writeheader()
        for l in lancamentos:
            escritor.writerow(self._linha(l))
        return saida.getvalue()


class ExportadorJSON(Exportador):
    extensao, content_type = "json", "application/json; charset=utf-8"

    def gerar(self, lancamentos) -> str:
        return json.dumps([self._linha(l) for l in lancamentos], ensure_ascii=False, indent=2)


def obter_exportador(formato: str) -> Exportador:
    exportadores = {"csv": ExportadorCSV, "json": ExportadorJSON}
    try:
        return exportadores[formato]()
    except KeyError:
        raise FormatoNaoSuportadoError(f"Formato não suportado: {formato}") from None
