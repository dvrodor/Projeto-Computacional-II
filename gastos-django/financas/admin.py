from django.contrib import admin

from .models import Categoria, Despesa, Orcamento, Receita


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "tipo", "usuario")
    list_filter = ("tipo",)


@admin.register(Despesa, Receita)
class LancamentoAdmin(admin.ModelAdmin):
    list_display = ("descricao", "valor", "categoria", "data", "usuario")
    list_filter = ("categoria", "data")
    search_fields = ("descricao",)


@admin.register(Orcamento)
class OrcamentoAdmin(admin.ModelAdmin):
    list_display = ("categoria", "mes", "ano", "limite", "usuario")
