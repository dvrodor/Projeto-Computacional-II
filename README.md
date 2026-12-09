# Gastos — Controle de Despesas Pessoais e Renda

> Aplicação web em **Django (Python)** para registrar receitas e despesas, definir orçamentos mensais e enxergar para onde o dinheiro está indo.

- **Demonstração online (GitHub Pages):** `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`
- **Repositório:** `https://github.com/SEU-USUARIO/NOME-DO-REPOSITORIO`
- **Diagrama de classes:** [`diagramas/diagrama-de-classes.md`](diagramas/diagrama-de-classes.md)

---

## 1. Título

**Gastos — Sistema de Controle de Despesas Pessoais e Renda**

## 2. Descrição

O Gastos permite que cada pessoa registre tudo o que ganha e tudo o que gasta, organize os lançamentos em categorias, acompanhe o saldo do mês e defina um limite de gasto por categoria. O painel mostra o saldo, a parte da renda já consumida, a média por despesa, o gasto por categoria e a evolução dos últimos seis meses. Os dados ficam salvos em banco de dados e cada usuário só vê os próprios registros.

Este projeto refaz, do zero, o *Sistema de Controle de Despesas Pessoais* da primeira entrega (aplicação de terminal em Python com dados em JSON), mantendo a ideia central e acrescentando as melhorias obrigatórias da disciplina: **interface gráfica** e **persistência de dados**.

### Problema identificado

Pequenos gastos do dia a dia se acumulam e, sem um registro organizado, a pessoa não sabe quanto gasta, em quê gasta e se está dentro do que pode gastar. Quando o controle falha, o resultado costuma aparecer semanas depois: o dinheiro acaba antes do fim do mês, surgem dívidas e fica difícil planejar. O sistema ataca isso tornando o registro rápido e mostrando o resultado de forma visual.

## 3. Justificativa

O controle financeiro pessoal é um problema real e comum, e a falta dele costuma gerar endividamento. Resolvê-lo exige armazenar dados de forma confiável, validar entradas, fazer cálculos corretos e apresentar o resultado de forma clara, o que reúne boa parte do conteúdo da disciplina em um único produto. O projeto também exercita práticas de engenharia de software: separação em camadas, testes automatizados, integração contínua e documentação.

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
9. Validar os dados e tratar erros sem derrubar a aplicação.
10. Cobrir as regras principais com testes automatizados.

## 5. Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| Conta de usuário | Cadastro, entrada e saída. Cada pessoa vê somente os próprios dados. |
| Despesas e receitas | CRUD completo com descrição, valor, categoria, data e observação. |
| Categorias | Sete de despesa e duas de receita já vêm prontas; o usuário pode criar, editar e excluir. Categoria com lançamentos não pode ser excluída. |
| Filtros | Por tipo, categoria, intervalo de datas e busca na descrição. |
| Painel mensal | Saldo, percentual da renda gasta, média por despesa, gráfico por categoria, histórico de seis meses e navegação entre meses. |
| Orçamentos | Limite por categoria e mês, com barra de progresso (verde, âmbar e vermelho). |
| Exportação | Download do extrato filtrado em CSV ou JSON. |
| Validações | Valor maior que zero, categoria do tipo e do dono corretos, datas válidas, nomes e orçamentos sem duplicidade. |

## 6. Melhorias em relação à primeira versão

| Antes (README da primeira entrega) | Agora |
|---|---|
| Interface de terminal | **Interface gráfica web** responsiva, com gráficos |
| Dados em `data/despesas.json` | **Banco de dados** (SQLite via Django ORM), com migrações |
| Apenas despesas | Despesas **e receitas**, saldo e orçamentos |
| Categorias fixas | Categorias editáveis por usuário |
| Um único usuário | Contas separadas com autenticação |
| `unittest` básico | 22 testes automatizados + GitHub Actions |
| Execução local | Demonstração publicada no **GitHub Pages** |

## 7. Temas de programação abordados

Os temas seguem a ementa da disciplina.

| Tema | Onde aparece |
|---|---|
| **Classes, objetos, atributos e métodos** | `Categoria`, `Despesa`, `Receita`, `Orcamento` em `financas/models.py` |
| **Abstração e classe abstrata** | `Lancamento` é abstrata (`abstract = True`) e define o contrato que as subclasses cumprem |
| **Herança** | `Despesa` e `Receita` herdam de `Lancamento` |
| **Polimorfismo** | `sinal` e `rotulo` são sobrescritos; `valor_assinado` e o extrato tratam qualquer lançamento do mesmo jeito |
| **Interface** | `Exportador` (`abc.ABC`) com `ExportadorCSV` e `ExportadorJSON` em `services.py` |
| **Encapsulamento** | Regras de validação dentro dos modelos; cálculos em `ResumoFinanceiro`; views só orquestram |
| **Relacionamento entre classes** | Usuário 1—N Categoria; Categoria 1—N Lançamento; Categoria 1—N Orçamento (associação, agregação e dependência no diagrama) |
| **Tratamento de exceções** | `ValidationError`, `FormatoNaoSuportadoError`, `ProtectedError` tratados e convertidos em mensagens ao usuário |
| **Interface gráfica** | Templates Django, CSS próprio e gráficos com Chart.js |
| **Persistência de dados** | Django ORM + SQLite; na demo estática, `localStorage` |
| **Testes automatizados** | `financas/tests.py` (Django `TestCase`) |

## 8. Tecnologias

- **Python 3.12** e **Django** (ORM, autenticação, formulários, views baseadas em classe, sistema de testes)
- **SQLite** como banco de dados
- **HTML5, CSS3 e JavaScript** (sem framework de front-end)
- **GitHub** (repositório), **GitHub Actions** (testes) e **GitHub Pages** (demonstração)

## 9. Bibliotecas

| Biblioteca | Uso |
|---|---|
| Django | Framework web, ORM, autenticação e testes |
| Chart.js 4.4.1 (CDN) | Gráficos de rosca e de barras |
| Manrope (Google Fonts) | Tipografia da interface |
| Biblioteca padrão do Python: `abc`, `csv`, `json`, `io`, `decimal`, `datetime`, `calendar` | Classes abstratas, exportação, valores monetários e datas |

## 10. Estrutura do repositório

```text
.
├── README.md                    # este relatório
├── requirements.txt
├── manage.py
├── config/                      # configurações do projeto Django
├── financas/                    # aplicação
│   ├── models.py                # domínio e persistência
│   ├── services.py              # resumo, extrato, exportadores
│   ├── forms.py  views.py  urls.py  admin.py
│   ├── exceptions.py
│   ├── tests.py                 # 22 testes
│   ├── templatetags/moeda.py    # formatação em reais
│   └── management/commands/popular_exemplo.py
├── templates/                   # telas HTML
├── static/                      # CSS e JavaScript
├── diagramas/diagrama-de-classes.md
├── scripts/configurar_repo.py   # preenche usuário/repositório no README
├── docs/                        # demonstração estática (GitHub Pages)
│   ├── index.html
│   └── assets/ (app.js, app.css)
└── .github/workflows/testes.yml # integração contínua
```

## 11. Como executar

### Aplicação Django completa (com banco de dados)

```bash
git clone https://github.com/SEU-USUARIO/NOME-DO-REPOSITORIO.git
cd NOME-DO-REPOSITORIO
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py popular_exemplo # opcional: usuário demo / senha demo12345
python manage.py runserver
```

Abra `http://127.0.0.1:8000/`. Para rodar os testes: `python manage.py test`.

### Demonstração no GitHub Pages

O GitHub Pages hospeda apenas arquivos estáticos e **não executa Python**. Por isso a pasta `docs/` traz uma versão da aplicação em JavaScript que reproduz as mesmas classes e regras (`Lancamento` abstrata, `Despesa`, `Receita`, `Orcamento`, `Resumo`, exportadores) e guarda os dados no `localStorage` do navegador. Para publicar:

1. No GitHub, abra **Settings → Pages**.
2. Em **Build and deployment**, escolha **Deploy from a branch**.
3. Selecione a branch `main` e a pasta **/docs**, e salve.
4. Em alguns minutos o site fica em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.

A versão completa em Django pode ser hospedada em um serviço que execute Python (por exemplo, PythonAnywhere ou Render). Nesse caso, defina `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` e `DJANGO_ALLOWED_HOSTS`.

## 12. Distribuição das tarefas

> Preencha com os nomes reais do grupo antes de entregar.

| Integrante | Responsabilidades |
|---|---|
| _Nome 1_ | Modelagem de classes e diagrama; `models.py` |
| _Nome 2_ | Regras de negócio (`services.py`), exportação e exceções |
| _Nome 3_ | Interface gráfica: templates, CSS e gráficos |
| _Nome 4_ | Testes automatizados, GitHub Actions e publicação no Pages |
| Todos | Relatório, revisão de código e defesa oral |

## 13. Roteiro sugerido para a defesa oral

1. **Problema:** por que controle financeiro importa (seção 2).
2. **Demonstração:** cadastrar uma despesa, ver o painel mudar, estourar um orçamento, filtrar e exportar.
3. **Diagrama de classes:** mostrar `Lancamento` abstrata, a herança e o `Exportador` como interface.
4. **Código:** abrir `models.py` (validação e polimorfismo) e `services.py` (resumo e exportação).
5. **Persistência:** mostrar as migrações e o banco; explicar o papel do `localStorage` na demo.
6. **Testes:** rodar `python manage.py test` ao vivo.
7. **Limitações e próximos passos:** metas de economia, lançamentos recorrentes, importação de extratos.

## 14. Licença

Projeto acadêmico. Defina a licença conforme combinado com o professor.
