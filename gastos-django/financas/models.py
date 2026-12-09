"""Camada de domínio e persistência (Django ORM).

Conceitos de POO aplicados aqui:
- Abstração/Herança: ``Lancamento`` é abstrata; ``Despesa`` e ``Receita`` herdam dela.
- Polimorfismo: ``sinal`` e ``rotulo`` são sobrescritos nas subclasses e
  ``valor_assinado`` funciona igual para qualquer lançamento.
- Encapsulamento: regras de validação ficam dentro dos próprios modelos.
"""
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum


class Categoria(models.Model):
    """Agrupa lançamentos. Cada categoria é de despesa ou de receita."""

    TIPO_DESPESA = "despesa"
    TIPO_RECEITA = "receita"
    TIPOS = [(TIPO_DESPESA, "Despesa"), (TIPO_RECEITA, "Receita")]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categorias")
    nome = models.CharField(max_length=60)
    tipo = models.CharField(max_length=10, choices=TIPOS, default=TIPO_DESPESA)
    cor = models.CharField(max_length=7, default="#0E5A64", help_text="Cor em hexadecimal, ex.: #0E5A64")

    class Meta:
        ordering = ["tipo", "nome"]
        constraints = [
            models.UniqueConstraint(fields=["usuario", "nome", "tipo"], name="categoria_unica_por_usuario")
        ]

    def __str__(self):
        return self.nome


class Lancamento(models.Model):
    """Classe abstrata: tudo o que entra ou sai do bolso do usuário."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="%(class)ss"
    )
    descricao = models.CharField("descrição", max_length=120)
    valor = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="%(class)ss")
    data = models.DateField(default=date.today)
    observacao = models.TextField("observação", blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    # Cada subclasse define estes atributos (contrato da classe abstrata).
    sinal = 0
    rotulo = ""
    tipo_categoria = ""

    class Meta:
        abstract = True
        ordering = ["-data", "-id"]

    def __str__(self):
        return f"{self.descricao} ({self.valor})"

    @property
    def valor_assinado(self) -> Decimal:
        """Positivo para receitas, negativo para despesas (polimorfismo)."""
        return self.valor * self.sinal

    def clean(self):
        super().clean()
        if self.valor is not None and self.valor <= 0:
            raise ValidationError({"valor": "O valor deve ser maior que zero."})
        if self.categoria_id and self.categoria.tipo != self.tipo_categoria:
            raise ValidationError({"categoria": f"Escolha uma categoria de {self.rotulo.lower()}."})
        if self.categoria_id and self.usuario_id and self.categoria.usuario_id != self.usuario_id:
            raise ValidationError({"categoria": "Categoria inválida."})


class Despesa(Lancamento):
    sinal = -1
    rotulo = "Despesa"
    tipo_categoria = Categoria.TIPO_DESPESA
    slug = "despesa"


class Receita(Lancamento):
    sinal = 1
    rotulo = "Receita"
    tipo_categoria = Categoria.TIPO_RECEITA
    slug = "receita"


MODELOS_POR_TIPO = {"despesa": Despesa, "receita": Receita}


class Orcamento(models.Model):
    """Limite mensal de gastos para uma categoria de despesa."""

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orcamentos")
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name="orcamentos")
    ano = models.PositiveSmallIntegerField()
    mes = models.PositiveSmallIntegerField()
    limite = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])

    class Meta:
        ordering = ["-ano", "-mes", "categoria__nome"]
        constraints = [
            models.UniqueConstraint(fields=["usuario", "categoria", "ano", "mes"], name="orcamento_unico_por_mes")
        ]

    def __str__(self):
        return f"{self.categoria} {self.mes:02d}/{self.ano}"

    def clean(self):
        super().clean()
        if not 1 <= (self.mes or 0) <= 12:
            raise ValidationError({"mes": "O mês deve estar entre 1 e 12."})
        if self.categoria_id and self.categoria.tipo != Categoria.TIPO_DESPESA:
            raise ValidationError({"categoria": "Orçamentos só valem para categorias de despesa."})

    @property
    def gasto(self) -> Decimal:
        total = Despesa.objects.filter(
            usuario=self.usuario_id, categoria=self.categoria_id, data__year=self.ano, data__month=self.mes
        ).aggregate(t=Sum("valor"))["t"]
        return total or Decimal("0")

    @property
    def percentual(self) -> int:
        return int((self.gasto / self.limite) * 100) if self.limite else 0

    @property
    def status(self) -> str:
        """ok < 80%, atenção de 80% a 100%, estourado acima de 100%."""
        p = self.percentual
        if p > 100:
            return "estourado"
        return "atencao" if p >= 80 else "ok"

    @property
    def restante(self) -> Decimal:
        return self.limite - self.gasto
