from datetime import date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import ProtectedError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, FormView, ListView, TemplateView, UpdateView

from .exceptions import FormatoNaoSuportadoError
from .forms import CadastroForm, CategoriaForm, FiltroForm, FORMULARIOS, OrcamentoForm
from .models import MODELOS_POR_TIPO, Categoria, Orcamento
from .services import (Extrato, ResumoFinanceiro, criar_categorias_padrao, historico_mensal, obter_exportador,
                       orcamentos_do_mes, primeiro_dia, ultimo_dia)


class CadastroView(FormView):
    template_name = "registration/cadastro.html"
    form_class = CadastroForm
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        usuario = form.save()
        criar_categorias_padrao(usuario)
        login(self.request, usuario)
        messages.success(self.request, "Conta criada. Já deixamos algumas categorias prontas para você.")
        return super().form_valid(form)


class PropriedadeMixin(LoginRequiredMixin):
    """Garante que cada pessoa só enxergue e altere os próprios dados."""

    def get_queryset(self):
        return super().get_queryset().filter(usuario=self.request.user)


class UsuarioMixin(PropriedadeMixin):
    """Para telas com formulário: injeta o usuário no formulário e no objeto salvo."""

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["usuario"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)


def mes_da_requisicao(request):
    """Lê ?mes=AAAA-MM; se inválido usa o mês atual."""
    hoje = date.today()
    try:
        ano, mes = map(int, request.GET.get("mes", "").split("-"))
        primeiro_dia(ano, mes)
    except ValueError:
        ano, mes = hoje.year, hoje.month
    return ano, mes


def mes_vizinho(ano, mes, delta):
    mes += delta
    if mes < 1:
        return ano - 1, 12
    if mes > 12:
        return ano + 1, 1
    return ano, mes


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "financas/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ano, mes = mes_da_requisicao(self.request)
        usuario = self.request.user
        resumo = ResumoFinanceiro(usuario, primeiro_dia(ano, mes), ultimo_dia(ano, mes))
        por_categoria = resumo.despesas_por_categoria()
        anterior, proximo = mes_vizinho(ano, mes, -1), mes_vizinho(ano, mes, 1)
        extrato = Extrato(usuario, inicio=primeiro_dia(ano, mes), fim=ultimo_dia(ano, mes)).itens()
        ctx.update(
            resumo=resumo, ano=ano, mes=mes, por_categoria=por_categoria,
            orcamentos=orcamentos_do_mes(usuario, ano, mes), recentes=extrato[:6],
            mes_anterior="%d-%02d" % anterior, mes_proximo="%d-%02d" % proximo,
            grafico_categorias={"rotulos": [c["nome"] for c in por_categoria],
                                "valores": [float(c["total"]) for c in por_categoria],
                                "cores": [c["cor"] for c in por_categoria]},
            grafico_historico=historico_mensal(usuario, ano, mes),
        )
        return ctx


class ExtratoView(LoginRequiredMixin, TemplateView):
    template_name = "financas/lancamentos.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        filtro = FiltroForm(self.request.GET or None, usuario=self.request.user)
        itens, total_r, total_d = [], 0, 0
        if filtro.is_valid():
            d = filtro.cleaned_data
            itens = Extrato(self.request.user, d["tipo"], d["categoria"], d["inicio"], d["fim"], d["busca"]).itens()
        elif not self.request.GET:
            itens = Extrato(self.request.user).itens()
        for i in itens:
            if i.sinal > 0:
                total_r += i.valor
            else:
                total_d += i.valor
        ctx.update(filtro=filtro, itens=itens, total_receitas=total_r, total_despesas=total_d,
                   consulta=self.request.GET.urlencode())
        return ctx


class LancamentoMixin(PropriedadeMixin):
    """Resolve modelo e formulário pelo tipo da URL (despesa ou receita)."""

    template_name = "financas/form.html"
    success_url = reverse_lazy("lancamentos")

    def dispatch(self, request, *args, **kwargs):
        self.tipo = kwargs["tipo"]
        if self.tipo not in MODELOS_POR_TIPO:
            raise Http404
        self.model = MODELOS_POR_TIPO[self.tipo]
        if not isinstance(self, DeleteView):  # exclusão usa o formulário vazio padrão
            self.form_class = FORMULARIOS[self.tipo]
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["tipo"], ctx["rotulo"] = self.tipo, self.model.rotulo
        return ctx


class LancamentoCreate(UsuarioMixin, LancamentoMixin, CreateView):
    def form_valid(self, form):
        messages.success(self.request, f"{self.model.rotulo} registrada.")
        return super().form_valid(form)


class LancamentoUpdate(UsuarioMixin, LancamentoMixin, UpdateView):
    def form_valid(self, form):
        messages.success(self.request, "Alterações salvas.")
        return super().form_valid(form)


class LancamentoDelete(LancamentoMixin, DeleteView):
    template_name = "financas/confirmar_exclusao.html"

    def form_valid(self, form):
        messages.success(self.request, f"{self.model.rotulo} excluída.")
        return super().form_valid(form)


class CategoriaList(LoginRequiredMixin, ListView):
    template_name = "financas/categorias.html"
    context_object_name = "categorias"

    def get_queryset(self):
        return Categoria.objects.filter(usuario=self.request.user)


class CategoriaMixin(PropriedadeMixin):
    model = Categoria
    form_class = CategoriaForm
    template_name = "financas/form.html"
    success_url = reverse_lazy("categorias")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["rotulo"] = "Categoria"
        return ctx


class CategoriaCreate(UsuarioMixin, CategoriaMixin, CreateView):
    pass


class CategoriaUpdate(UsuarioMixin, CategoriaMixin, UpdateView):
    pass


class CategoriaDelete(CategoriaMixin, DeleteView):
    template_name = "financas/confirmar_exclusao.html"

    def form_valid(self, form):
        try:
            resposta = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Essa categoria tem lançamentos. Mova ou exclua os lançamentos antes de removê-la.")
            return redirect(self.success_url)
        messages.success(self.request, "Categoria excluída.")
        return resposta


class OrcamentoList(LoginRequiredMixin, ListView):
    template_name = "financas/orcamentos.html"
    context_object_name = "orcamentos"

    def get_queryset(self):
        return Orcamento.objects.filter(usuario=self.request.user).select_related("categoria")


class OrcamentoMixin(PropriedadeMixin):
    model = Orcamento
    form_class = OrcamentoForm
    template_name = "financas/form.html"
    success_url = reverse_lazy("orcamentos")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["rotulo"] = "Orçamento"
        return ctx


class OrcamentoCreate(UsuarioMixin, OrcamentoMixin, CreateView):
    pass


class OrcamentoUpdate(UsuarioMixin, OrcamentoMixin, UpdateView):
    pass


class OrcamentoDelete(OrcamentoMixin, DeleteView):
    template_name = "financas/confirmar_exclusao.html"


class ExportarView(LoginRequiredMixin, View):
    def get(self, request, formato):
        try:
            exportador = obter_exportador(formato)
        except FormatoNaoSuportadoError:
            raise Http404
        filtro = FiltroForm(request.GET or None, usuario=request.user)
        if filtro.is_valid():
            d = filtro.cleaned_data
            itens = Extrato(request.user, d["tipo"], d["categoria"], d["inicio"], d["fim"], d["busca"]).itens()
        else:
            itens = Extrato(request.user).itens()
        resposta = HttpResponse(exportador.gerar(itens), content_type=exportador.content_type)
        resposta["Content-Disposition"] = f'attachment; filename="gastos.{exportador.extensao}"'
        return resposta
