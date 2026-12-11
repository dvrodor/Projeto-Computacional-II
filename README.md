# Gastos — Controle de Despesas Pessoais e Renda

Aplicação web em **Django (Python)** para registrar receitas e despesas, definir orçamentos mensais e enxergar para onde o dinheiro está indo. Uma demonstração navegável roda direto no **GitHub Pages**, a partir da pasta [`docs/`](docs/).

Diagrama de classes: [`diagramas/diagrama-de-classes.md`](diagramas/diagrama-de-classes.md)

Integrantes do Grupo: Pedro Nunes e Davi Rodor.
---

## 1. Título

**Gastos — Sistema de Controle de Despesas Pessoais e Renda**

## 2. Descrição

O Gastos permite que cada pessoa registre tudo o que ganha e tudo o que gasta, organize os lançamentos em categorias, acompanhe o saldo do mês e defina um limite de gasto por categoria. O painel mostra o saldo, a parte da renda já consumida, a média por despesa, o gasto por categoria e a evolução dos últimos seis meses. Os dados ficam salvos em banco de dados e cada usuário só vê os próprios registros.

O sistema é a evolução do Sistema de Controle de Despesas Pessoais em terminal, reconstruído do zero com interface gráfica, banco de dados, receitas, orçamentos e contas de usuário.

### Problema identificado

Pequenos gastos do dia a dia se acumulam e, sem um registro organizado, a pessoa não sabe quanto gasta, em quê gasta e se está dentro do que pode gastar. Quando o controle falha, o resultado costuma aparecer semanas depois: o dinheiro acaba antes do fim do mês, surgem dívidas e fica difícil planejar. O sistema ataca esse problema tornando o registro rápido e mostrando o resultado de forma visual.

## 3. Justificativa

O controle financeiro pessoal é um problema real e comum, e a falta dele costuma gerar endividamento. Resolvê-lo exige armazenar dados de forma confiável, validar entradas, fazer cálculos corretos e apresentar o resultado com clareza, o que reúne boa parte do conteúdo da disciplina em um único produto. O projeto também exercita práticas de engenharia de software: separação em camadas, testes automatizados, integração contínua e documentação.

## 4. Objetivos

**Geral:** oferecer uma aplicação simples e persistente para controlar receitas e despesas pessoais.

**Específicos:**

1. Cadastrar, listar, editar e excluir despesas e receitas.
2. Organizar lançamentos em categorias personalizáveis.
3. Filtrar por tipo, categoria, período e texto.
4. Calcular saldo, totais, média das despesas e gasto por categoria.
5. Definir orçamentos mensais por categoria e avisar quando passarem de 80%.
6. Exibir gráficos no painel.
7. Exportar os lançamentos em CSV e JSON.
8. Permitir contas de usuário com dados isolados.
9. Validar os dados e tratar erros sem interromper a aplicação.
10. Cobrir as regras principais com testes automatizados.

## 5. Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| Conta de usuário | Cadastro, entrada e saída. Cada pessoa vê somente os próprios dados. |
| Despesas e receitas | CRUD completo com descrição, valor, categoria, data e observação. |
| Categorias | Sete de despesa e duas de receita já vêm prontas; o usuário pode criar, editar e excluir. Categoria com lançamentos não pode ser excluída. |
| Filtros | Por tipo, categoria, intervalo de datas e busca na descrição. |
| Painel mensal | Saldo, percentual da renda gasta, média por despesa, gráfico por categoria, histórico de seis meses e navegação entre meses. |
| Orçamentos | Limite por categoria e mês, com barra de progresso verde, âmbar ou vermelha. |
| Exportação | Download do extrato filtrado em CSV ou JSON. |
| Validações | Valor maior que zero, categoria do tipo e do dono corretos, datas válidas, nomes e orçamentos sem duplicidade. |

### Regras de negócio

| Regra | Detalhe |
|---|---|
| Valor do lançamento | Sempre maior que zero; despesas entram com sinal negativo e receitas com sinal positivo no extrato. |
| Categoria do lançamento | Deve pertencer ao mesmo usuário e ter o mesmo tipo do lançamento (despesa ou receita). |
| Saldo do mês | Total de receitas menos total de despesas do mês selecionado. |
| Percentual da renda gasta | Total de despesas dividido pelo total de receitas do mês; zero quando não há receita. |
| Média por despesa | Total de despesas dividido pela quantidade de despesas do mês; zero quando não há despesa. |
| Status do orçamento | Verde abaixo de 80% do limite, âmbar de 80% a 100% e vermelho acima de 100%. |
| Orçamento | Um por categoria de despesa em cada mês. |
| Exclusão de categoria | Bloqueada enquanto houver lançamentos nela. |

## 6. Melhorias obrigatórias

### Interface gráfica

A interface é web e responsiva. No computador a navegação fica em uma barra lateral; no celular, em uma barra inferior. O painel traz um gráfico de rosca com os gastos por categoria, um gráfico de barras com receitas e despesas dos últimos seis meses e barras de progresso dos orçamentos. Formulários mostram mensagens de erro claras e o foco do teclado é visível em todos os controles.

### Persistência de dados

Na aplicação Django, os dados são gravados em banco SQLite pelo ORM do Django, com migrações versionadas. Na demonstração do GitHub Pages, que não executa Python, os mesmos dados ficam no `localStorage` do navegador.

## 7. Temas de programação abordados

| Tema | Onde aparece |
|---|---|
| Classes, objetos, atributos e métodos | `Categoria`, `Despesa`, `Receita` e `Orcamento` em `financas/models.py` |
| Abstração e classe abstrata | `Lancamento` é abstrata (`abstract = True`) e define o que toda despesa ou receita precisa ter |
| Herança | `Despesa` e `Receita` herdam de `Lancamento` |
| Polimorfismo | `sinal` e `rotulo` são sobrescritos; `valor_assinado` e o extrato tratam qualquer lançamento da mesma forma |
| Interface | `Exportador` (`abc.ABC`) com `ExportadorCSV` e `ExportadorJSON` em `services.py` |
| Encapsulamento | Validações dentro dos modelos, cálculos em `ResumoFinanceiro` e views apenas orquestrando |
| Relacionamento entre classes | Usuário 1–N Categoria; Categoria 1–N Lançamento; Categoria 1–N Orçamento |
| Tratamento de exceções | `ValidationError`, `FormatoNaoSuportadoError` e `ProtectedError` convertidos em mensagens ao usuário |
| Interface gráfica | Templates Django, CSS próprio e gráficos com Chart.js |
| Persistência de dados | Django ORM com SQLite; `localStorage` na demonstração |
| Testes automatizados | `financas/tests.py`, com `TestCase` do Django |

## 8. Arquitetura

| Camada | Arquivos | Responsabilidade |
|---|---|---|
| Domínio e persistência | `financas/models.py` | Entidades, relacionamentos e validações |
| Regras de negócio | `financas/services.py` | `Extrato` (consulta com filtros), `ResumoFinanceiro` (totais e médias), histórico mensal e exportadores |
| Interface | `financas/views.py`, `forms.py`, `urls.py`, `templates/`, `static/` | Telas, formulários e controle de acesso |
| Erros | `financas/exceptions.py` | Exceções de domínio |

As views baseadas em classe usam dois mixins: um restringe a consulta aos registros do usuário logado e outro injeta o usuário nos formulários. As telas de exclusão usam só o primeiro, pois não têm formulário de dados. Despesas e receitas compartilham as mesmas views, escolhidas pelo tipo informado na URL.

A pasta `docs/` contém uma versão em JavaScript que espelha o domínio: `Lancamento` abstrata, `Despesa`, `Receita`, `Orcamento`, `Resumo`, `Repositorio` (persistência em `localStorage`) e exportadores. O GitHub Pages só serve arquivos estáticos, por isso essa versão existe separadamente da aplicação Django.

## 9. Tecnologias

- Python 3.12 e Django (ORM, autenticação, formulários, views baseadas em classe e testes)
- SQLite
- HTML5, CSS3 e JavaScript, sem framework de front-end
- GitHub, GitHub Actions e GitHub Pages

## 10. Bibliotecas

| Biblioteca | Uso |
|---|---|
| Django | Framework web, ORM, autenticação e testes |
| Chart.js 4.4.1 | Gráficos de rosca e de barras |
| Manrope (Google Fonts) | Tipografia da interface |
| Biblioteca padrão do Python: `abc`, `csv`, `json`, `io`, `decimal`, `datetime`, `calendar` | Classes abstratas, exportação, valores monetários e datas |

## 11. Repositório

```text
.
├── README.md
├── requirements.txt
├── manage.py
├── config/                          configurações do projeto Django
├── financas/                        aplicação
│   ├── models.py
│   ├── services.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── exceptions.py
│   ├── tests.py
│   ├── templatetags/moeda.py
│   ├── migrations/
│   └── management/commands/popular_exemplo.py
├── templates/                       telas HTML
├── static/                          CSS e JavaScript
├── diagramas/diagrama-de-classes.md
├── docs/                            demonstração para o GitHub Pages
└── .github/workflows/testes.yml     testes automáticos a cada push
```

### Executar a aplicação Django

Com o projeto em uma pasta local e o Python 3.12 instalado:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py popular_exemplo
python manage.py runserver
```

No Windows, ative o ambiente com `.venv\Scripts\activate`. A aplicação abre em `http://127.0.0.1:8000/`. O comando `popular_exemplo` cria o usuário `demo` com a senha `demo12345`, com categorias, lançamentos e um orçamento de exemplo.

### Executar os testes

```bash
python manage.py test
```

São 22 testes, cobrindo modelos, regras de negócio, exportação, isolamento entre usuários e telas.

### Demonstração no GitHub Pages

A pasta `docs/` é publicada pelo GitHub Pages. Os dados da demonstração ficam no navegador de quem a acessa.

### Publicação em servidor

Em um serviço que execute Python, defina as variáveis de ambiente `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` e `DJANGO_ALLOWED_HOSTS`.

## 12. Distribuição das tarefas

| Frente de trabalho | Entregas |
|---|---|
| Modelagem | Diagrama de classes, entidades e relacionamentos em `models.py` |
| Regras de negócio | `services.py`, exceções, validações e exportação |
| Interface gráfica | Templates, CSS, gráficos e demonstração em `docs/` |
| Qualidade | Testes automatizados, integração contínua e publicação no GitHub Pages |
| Documentação | Relatório, diagrama de classes atualizado e organização do repositório |
