from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Categoria, Despesa, Orcamento, Receita


class DataInput(forms.DateInput):
    input_type = "date"

    def __init__(self, **kw):
        super().__init__(format="%Y-%m-%d", **kw)


class LancamentoForm(forms.ModelForm):
    """Formulário-base de despesa/receita; só mostra categorias do usuário e do tipo certo."""

    class Meta:
        fields = ["descricao", "valor", "categoria", "data", "observacao"]
        widgets = {"data": DataInput(), "observacao": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario
        self.fields["categoria"].queryset = Categoria.objects.filter(
            usuario=usuario, tipo=self._meta.model.tipo_categoria
        )

    def _post_clean(self):
        self.instance.usuario = self.usuario  # necessário para validar a categoria no clean() do modelo
        super()._post_clean()


class DespesaForm(LancamentoForm):
    class Meta(LancamentoForm.Meta):
        model = Despesa


class ReceitaForm(LancamentoForm):
    class Meta(LancamentoForm.Meta):
        model = Receita


FORMULARIOS = {"despesa": DespesaForm, "receita": ReceitaForm}


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nome", "tipo", "cor"]
        widgets = {"cor": forms.TextInput(attrs={"type": "color"})}

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario

    def clean(self):
        dados = super().clean()
        nome, tipo = dados.get("nome"), dados.get("tipo")
        if nome and tipo:
            existe = Categoria.objects.filter(usuario=self.usuario, nome__iexact=nome, tipo=tipo)
            if self.instance.pk:
                existe = existe.exclude(pk=self.instance.pk)
            if existe.exists():
                raise forms.ValidationError("Você já tem uma categoria com esse nome e tipo.")
        return dados


MESES = [(i, n) for i, n in enumerate(
    ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto",
     "Setembro", "Outubro", "Novembro", "Dezembro"], start=1)]


class OrcamentoForm(forms.ModelForm):
    mes = forms.TypedChoiceField(choices=MESES, coerce=int, label="Mês")

    class Meta:
        model = Orcamento
        fields = ["categoria", "mes", "ano", "limite"]

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario
        self.fields["categoria"].queryset = Categoria.objects.filter(usuario=usuario, tipo=Categoria.TIPO_DESPESA)
        if not self.instance.pk:
            hoje = date.today()
            self.initial.setdefault("mes", hoje.month)
            self.initial.setdefault("ano", hoje.year)

    def _post_clean(self):
        self.instance.usuario = self.usuario
        super()._post_clean()

    def validate_unique(self):
        pass  # a unicidade (usuário, categoria, mês) é checada em clean() com mensagem amigável

    def clean(self):
        dados = super().clean()
        cat, ano, mes = dados.get("categoria"), dados.get("ano"), dados.get("mes")
        if cat and ano and mes:
            existe = Orcamento.objects.filter(usuario=self.usuario, categoria=cat, ano=ano, mes=mes)
            if self.instance.pk:
                existe = existe.exclude(pk=self.instance.pk)
            if existe.exists():
                raise forms.ValidationError("Já existe um orçamento dessa categoria para esse mês.")
        return dados


class FiltroForm(forms.Form):
    TIPOS = [("", "Despesas e receitas"), ("despesa", "Só despesas"), ("receita", "Só receitas")]
    tipo = forms.ChoiceField(choices=TIPOS, required=False)
    categoria = forms.ModelChoiceField(queryset=Categoria.objects.none(), required=False, empty_label="Todas as categorias")
    inicio = forms.DateField(required=False, widget=DataInput(), label="De")
    fim = forms.DateField(required=False, widget=DataInput(), label="Até")
    busca = forms.CharField(required=False, label="Buscar", widget=forms.TextInput(attrs={"placeholder": "Descrição"}))

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.filter(usuario=usuario)

    def clean(self):
        dados = super().clean()
        if dados.get("inicio") and dados.get("fim") and dados["inicio"] > dados["fim"]:
            raise forms.ValidationError("A data inicial não pode ser depois da data final.")
        return dados


class CadastroForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "email"]
