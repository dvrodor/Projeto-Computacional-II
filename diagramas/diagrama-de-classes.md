# Diagrama de classes

O GitHub renderiza o bloco abaixo automaticamente (Mermaid). Atualize este arquivo sempre que uma classe mudar.

```mermaid
classDiagram
    direction LR

    class Categoria {
        +usuario : User
        +nome : str
        +tipo : despesa | receita
        +cor : str
    }

    class Lancamento {
        <<abstract>>
        +usuario : User
        +descricao : str
        +valor : Decimal
        +categoria : Categoria
        +data : date
        +observacao : str
        +sinal : int*
        +rotulo : str*
        +tipo_categoria : str*
        +valor_assinado() Decimal
        +clean() void
    }
    class Despesa {
        +sinal = -1
        +rotulo = "Despesa"
    }
    class Receita {
        +sinal = +1
        +rotulo = "Receita"
    }

    class Orcamento {
        +usuario : User
        +categoria : Categoria
        +ano : int
        +mes : int
        +limite : Decimal
        +gasto() Decimal
        +percentual() int
        +status() ok | atencao | estourado
        +restante() Decimal
    }

    class Extrato {
        +itens() list~Lancamento~
    }
    class ResumoFinanceiro {
        +total_receitas() Decimal
        +total_despesas() Decimal
        +saldo() Decimal
        +media_despesas() Decimal
        +percentual_gasto() int
        +despesas_por_categoria() list
    }

    class Exportador {
        <<interface>>
        +gerar(lancamentos) str*
    }
    class ExportadorCSV {
        +gerar(lancamentos) str
    }
    class ExportadorJSON {
        +gerar(lancamentos) str
    }

    class FinancasError
    class FormatoNaoSuportadoError

    Lancamento <|-- Despesa
    Lancamento <|-- Receita
    Exportador <|.. ExportadorCSV
    Exportador <|.. ExportadorJSON
    FinancasError <|-- FormatoNaoSuportadoError

    Categoria "1" o-- "*" Lancamento : classifica
    Categoria "1" o-- "*" Orcamento : limita
    Extrato ..> Lancamento : consulta
    ResumoFinanceiro ..> Despesa : soma
    ResumoFinanceiro ..> Receita : soma
    Orcamento ..> Despesa : calcula gasto
    Exportador ..> Lancamento : serializa
```

## Camadas

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| Domínio e persistência | `financas/models.py` | Entidades e regras de validação (ORM) |
| Regras de negócio | `financas/services.py` | Resumo, extrato com filtros, exportação |
| Interface | `financas/views.py`, `forms.py`, `templates/` | Telas, formulários e controle de acesso |
| Erros | `financas/exceptions.py` | Exceções de domínio |
