"""Exceções de domínio do sistema de finanças."""


class FinancasError(Exception):
    """Classe-base para todos os erros de regra de negócio."""


class FormatoNaoSuportadoError(FinancasError):
    """Formato de exportação desconhecido."""
