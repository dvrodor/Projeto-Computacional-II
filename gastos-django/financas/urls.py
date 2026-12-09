from django.urls import path

from . import views

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("lancamentos/", views.ExtratoView.as_view(), name="lancamentos"),
    path("lancamentos/novo/<str:tipo>/", views.LancamentoCreate.as_view(), name="lancamento_novo"),
    path("lancamentos/<str:tipo>/<int:pk>/editar/", views.LancamentoUpdate.as_view(), name="lancamento_editar"),
    path("lancamentos/<str:tipo>/<int:pk>/excluir/", views.LancamentoDelete.as_view(), name="lancamento_excluir"),
    path("categorias/", views.CategoriaList.as_view(), name="categorias"),
    path("categorias/nova/", views.CategoriaCreate.as_view(), name="categoria_nova"),
    path("categorias/<int:pk>/editar/", views.CategoriaUpdate.as_view(), name="categoria_editar"),
    path("categorias/<int:pk>/excluir/", views.CategoriaDelete.as_view(), name="categoria_excluir"),
    path("orcamentos/", views.OrcamentoList.as_view(), name="orcamentos"),
    path("orcamentos/novo/", views.OrcamentoCreate.as_view(), name="orcamento_novo"),
    path("orcamentos/<int:pk>/editar/", views.OrcamentoUpdate.as_view(), name="orcamento_editar"),
    path("orcamentos/<int:pk>/excluir/", views.OrcamentoDelete.as_view(), name="orcamento_excluir"),
    path("exportar/<str:formato>/", views.ExportarView.as_view(), name="exportar"),
    path("cadastro/", views.CadastroView.as_view(), name="cadastro"),
]
