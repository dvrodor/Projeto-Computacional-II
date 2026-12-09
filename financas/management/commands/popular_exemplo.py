"""Cria um usuário de demonstração com dados de exemplo (útil para a defesa oral)."""
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from financas.models import Categoria, Despesa, Orcamento, Receita
from financas.services import criar_categorias_padrao


class Command(BaseCommand):
    help = "Cria o usuário demo (senha: demo12345) com categorias, lançamentos e um orçamento."

    def handle(self, *args, **opcoes):
        usuario, criado = User.objects.get_or_create(username="demo")
        if not criado:
            self.stdout.write("Usuário demo já existe; nada foi alterado.")
            return
        usuario.set_password("demo12345")
        usuario.save()
        criar_categorias_padrao(usuario)
        cat = lambda nome: Categoria.objects.get(usuario=usuario, nome=nome)
        hoje = date.today()
        dia = lambda n: date(hoje.year, hoje.month, min(n, 28))
        Receita.objects.create(usuario=usuario, descricao="Salário", valor=Decimal("4200"), categoria=cat("Salário"), data=dia(1))
        for desc, nome, valor, d in [("Mercado", "Alimentação", "386.90", 3), ("Almoço", "Alimentação", "35.00", 5),
                                     ("Aluguel", "Moradia", "1100.00", 5), ("Ônibus", "Transporte", "120.00", 6),
                                     ("Cinema", "Lazer", "58.00", 8), ("Farmácia", "Saúde", "74.50", 9)]:
            Despesa.objects.create(usuario=usuario, descricao=desc, valor=Decimal(valor), categoria=cat(nome), data=dia(d))
        Orcamento.objects.create(usuario=usuario, categoria=cat("Alimentação"), ano=hoje.year, mes=hoje.month, limite=Decimal("500"))
        self.stdout.write(self.style.SUCCESS("Usuário demo criado (login: demo / senha: demo12345)."))
