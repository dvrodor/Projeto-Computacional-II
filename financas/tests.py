import json
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .exceptions import FormatoNaoSuportadoError
from .models import Categoria, Despesa, Orcamento, Receita
from .services import (Extrato, ExportadorCSV, ExportadorJSON, ResumoFinanceiro, criar_categorias_padrao,
                       obter_exportador)


class BaseTeste(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ana", password="senha-forte-123")
        criar_categorias_padrao(self.user)
        self.alim = Categoria.objects.get(usuario=self.user, nome="Alimentação")
        self.transp = Categoria.objects.get(usuario=self.user, nome="Transporte")
        self.salario = Categoria.objects.get(usuario=self.user, nome="Salário")

    def despesa(self, valor="35.00", cat=None, dia=25, mes=9, desc="Almoço"):
        return Despesa.objects.create(usuario=self.user, descricao=desc, valor=Decimal(valor),
                                      categoria=cat or self.alim, data=date(2026, mes, dia))


class ModeloTests(BaseTeste):
    def test_polimorfismo_valor_assinado(self):
        d = self.despesa("10")
        r = Receita.objects.create(usuario=self.user, descricao="Pix", valor=Decimal("10"), categoria=self.salario)
        self.assertEqual(d.valor_assinado, Decimal("-10"))
        self.assertEqual(r.valor_assinado, Decimal("10"))

    def test_valor_deve_ser_positivo(self):
        d = Despesa(usuario=self.user, descricao="x", valor=Decimal("0"), categoria=self.alim)
        with self.assertRaises(ValidationError):
            d.full_clean()

    def test_categoria_de_tipo_errado_e_recusada(self):
        d = Despesa(usuario=self.user, descricao="x", valor=Decimal("5"), categoria=self.salario)
        with self.assertRaises(ValidationError):
            d.full_clean()

    def test_categoria_de_outro_usuario_e_recusada(self):
        outro = User.objects.create_user("beto", password="senha-forte-123")
        criar_categorias_padrao(outro)
        cat = Categoria.objects.get(usuario=outro, nome="Lazer")
        d = Despesa(usuario=self.user, descricao="x", valor=Decimal("5"), categoria=cat)
        with self.assertRaises(ValidationError):
            d.full_clean()

    def test_orcamento_status(self):
        o = Orcamento.objects.create(usuario=self.user, categoria=self.alim, ano=2026, mes=9, limite=Decimal("100"))
        self.assertEqual(o.status, "ok")
        self.despesa("85")
        self.assertEqual(o.status, "atencao")
        self.despesa("30", dia=26)
        self.assertEqual(o.status, "estourado")
        self.assertEqual(o.restante, Decimal("-15"))

    def test_orcamento_so_para_despesa(self):
        o = Orcamento(usuario=self.user, categoria=self.salario, ano=2026, mes=9, limite=Decimal("10"))
        with self.assertRaises(ValidationError):
            o.full_clean()


class ServicoTests(BaseTeste):
    def test_resumo(self):
        self.despesa("30"); self.despesa("70", cat=self.transp, dia=26)
        Receita.objects.create(usuario=self.user, descricao="Salário", valor=Decimal("500"),
                               categoria=self.salario, data=date(2026, 9, 5))
        self.despesa("999", mes=8)  # fora do período
        r = ResumoFinanceiro(self.user, date(2026, 9, 1), date(2026, 9, 30))
        self.assertEqual(r.total_despesas, Decimal("100"))
        self.assertEqual(r.total_receitas, Decimal("500"))
        self.assertEqual(r.saldo, Decimal("400"))
        self.assertEqual(r.media_despesas, Decimal("50.00"))
        self.assertEqual(r.percentual_gasto, 20)
        self.assertEqual([c["nome"] for c in r.despesas_por_categoria()], ["Transporte", "Alimentação"])

    def test_resumo_vazio_nao_divide_por_zero(self):
        r = ResumoFinanceiro(self.user, date(2026, 9, 1), date(2026, 9, 30))
        self.assertEqual(r.media_despesas, 0)
        self.assertEqual(r.percentual_gasto, 0)

    def test_extrato_filtros(self):
        self.despesa("30", desc="Pizza"); self.despesa("70", cat=self.transp, dia=10, desc="Ônibus")
        self.assertEqual(len(Extrato(self.user).itens()), 2)
        self.assertEqual(len(Extrato(self.user, categoria=self.transp).itens()), 1)
        self.assertEqual(len(Extrato(self.user, inicio=date(2026, 9, 20)).itens()), 1)
        self.assertEqual(len(Extrato(self.user, busca="pizza").itens()), 1)
        self.assertEqual(len(Extrato(self.user, tipo="receita").itens()), 0)

    def test_exportadores(self):
        self.despesa("30")
        itens = Extrato(self.user).itens()
        self.assertIn("Almoço", ExportadorCSV().gerar(itens))
        self.assertEqual(json.loads(ExportadorJSON().gerar(itens))[0]["valor"], "30.00")
        with self.assertRaises(FormatoNaoSuportadoError):
            obter_exportador("xml")


class ViewTests(BaseTeste):
    def setUp(self):
        super().setUp()
        self.client.login(username="ana", password="senha-forte-123")

    def test_paginas_exigem_login(self):
        self.client.logout()
        resp = self.client.get(reverse("dashboard"))
        self.assertRedirects(resp, "/contas/login/?next=/")

    def test_dashboard_abre(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard") + "?mes=lixo").status_code, 200)

    def test_criar_despesa(self):
        resp = self.client.post(reverse("lancamento_novo", args=["despesa"]), {
            "descricao": "Café", "valor": "8.50", "categoria": self.alim.pk, "data": "2026-09-25", "observacao": ""})
        self.assertRedirects(resp, reverse("lancamentos"))
        self.assertEqual(Despesa.objects.get().valor, Decimal("8.50"))

    def test_valor_negativo_mostra_erro(self):
        resp = self.client.post(reverse("lancamento_novo", args=["despesa"]), {
            "descricao": "Café", "valor": "-1", "categoria": self.alim.pk, "data": "2026-09-25"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Despesa.objects.count(), 0)

    def test_editar_e_excluir(self):
        d = self.despesa()
        self.client.post(reverse("lancamento_editar", args=["despesa", d.pk]), {
            "descricao": "Jantar", "valor": "50", "categoria": self.alim.pk, "data": "2026-09-25"})
        d.refresh_from_db()
        self.assertEqual(d.descricao, "Jantar")
        self.client.post(reverse("lancamento_excluir", args=["despesa", d.pk]))
        self.assertEqual(Despesa.objects.count(), 0)

    def test_nao_acessa_dados_de_outro_usuario(self):
        d = self.despesa()
        self.client.logout()
        User.objects.create_user("beto", password="senha-forte-123")
        self.client.login(username="beto", password="senha-forte-123")
        self.assertEqual(self.client.get(reverse("lancamento_editar", args=["despesa", d.pk])).status_code, 404)

    def test_tipo_invalido_404(self):
        self.assertEqual(self.client.get("/lancamentos/novo/xyz/").status_code, 404)

    def test_categoria_com_lancamento_nao_e_excluida(self):
        self.despesa()
        self.client.post(reverse("categoria_excluir", args=[self.alim.pk]))
        self.assertTrue(Categoria.objects.filter(pk=self.alim.pk).exists())

    def test_categoria_duplicada_e_recusada(self):
        resp = self.client.post(reverse("categoria_nova"), {"nome": "alimentação", "tipo": "despesa", "cor": "#112233"})
        self.assertEqual(resp.status_code, 200)

    def test_orcamento_duplicado_e_recusado(self):
        dados = {"categoria": self.alim.pk, "mes": 9, "ano": 2026, "limite": "300"}
        self.client.post(reverse("orcamento_novo"), dados)
        resp = self.client.post(reverse("orcamento_novo"), dados)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Orcamento.objects.count(), 1)

    def test_filtro_e_exportacao(self):
        self.despesa()
        self.assertContains(self.client.get(reverse("lancamentos") + "?categoria=%d" % self.alim.pk), "Almoço")
        resp = self.client.get(reverse("exportar", args=["csv"]))
        self.assertIn("attachment", resp["Content-Disposition"])
        self.assertEqual(self.client.get("/exportar/xml/").status_code, 404)

    def test_cadastro_cria_categorias_padrao(self):
        self.client.logout()
        resp = self.client.post(reverse("cadastro"), {
            "username": "novo", "password1": "uma-senha-bem-longa-9", "password2": "uma-senha-bem-longa-9"})
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertEqual(Categoria.objects.filter(usuario__username="novo").count(), 9)
