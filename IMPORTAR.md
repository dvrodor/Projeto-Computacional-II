# Como importar no seu repositório existente

O `gastos-django.zip` já vem com os arquivos na raiz (sem pasta extra), então basta extrair dentro do clone do seu repositório.

## 1. Preparar uma branch

```bash
git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
cd SEU-REPOSITORIO
git checkout -b refatoracao-django
```

## 2. Guardar a versão antiga

Isso mantém o histórico e evita conflito com o `README.md` e o `.gitignore` atuais. Ajuste os nomes conforme o que existe no seu repositório (`ls` para ver):

```bash
mkdir legado
git mv *.py data tests legado/ 2>/dev/null   # mova o que for código antigo
git mv README.md legado/README_antigo.md
git rm -q .gitignore 2>/dev/null
git commit -m "Move versão de terminal para legado/"
```

Se preferir apagar a versão antiga, use `git rm` em vez de `git mv`.

## 3. Extrair o projeto novo na raiz

Extraia o `gastos-django.zip` dentro da pasta do repositório (confirme a substituição se perguntado). No terminal:

```bash
unzip -o /caminho/para/gastos-django.zip -d .
```

No Windows, clique com o botão direito no zip e use "Extrair tudo" apontando para a pasta do repositório.

## 4. Preencher usuário e repositório no README

```bash
python scripts/configurar_repo.py SEU-USUARIO SEU-REPOSITORIO
```

Depois edite a seção **12. Distribuição das tarefas** do `README.md` com os nomes do grupo.

## 5. Conferir que tudo funciona

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py test
```

## 6. Enviar e ativar o GitHub Pages

```bash
git add -A
git commit -m "Refaz o projeto em Django com interface web e banco de dados"
git push -u origin refatoracao-django
```

Abra um Pull Request e faça o merge na `main`. Depois, no GitHub: **Settings → Pages → Deploy from a branch → `main` → pasta `/docs` → Save**. O endereço será `https://SEU-USUARIO.github.io/SEU-REPOSITORIO/`.

O GitHub Actions (aba **Actions**) passa a rodar os testes a cada push.
