"""Troca os marcadores do README pelo seu usuário e repositório do GitHub.

Uso (na raiz do projeto):
    python scripts/configurar_repo.py SEU-USUARIO NOME-DO-REPOSITORIO
"""
import sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit("Uso: python scripts/configurar_repo.py USUARIO REPOSITORIO")

usuario, repositorio = sys.argv[1:]
readme = Path(__file__).resolve().parent.parent / "README.md"
texto = readme.read_text(encoding="utf-8")
novo = texto.replace("SEU-USUARIO", usuario).replace("NOME-DO-REPOSITORIO", repositorio)
readme.write_text(novo, encoding="utf-8")
print(f"README atualizado: https://github.com/{usuario}/{repositorio}")
print(f"Pages (depois de ativar): https://{usuario}.github.io/{repositorio}/")
