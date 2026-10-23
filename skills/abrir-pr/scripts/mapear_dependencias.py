"""
Mapeia vinculos entre os projetos locais (ex: C:\_git\<projeto> ou C:\GitHub\<projeto>) atraves das
dependencias do package.json que apontam para outros repositorios da
organizacao GitHub (formato: "nome": "https://github.com/solussaude/nome#tag").
"""

import argparse
import json
import re
import sys
from pathlib import Path
from collections import defaultdict

PASTA_PADRAO = r"C:\_git" if Path(r"C:\_git").is_dir() else r"C:\GitHub"
OWNER_PADRAO = "solussaude"


def carregar_package_json(caminho: Path) -> dict | None:
    try:
        with open(caminho, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception as erro:
        print(f"[aviso] falha ao ler {caminho}: {erro}", file=sys.stderr)
        return None


def extrair_dependencias_internas(pkg: dict, padrao_dep: re.Pattern) -> dict[str, str]:
    deps = {}
    for secao in ("dependencies", "devDependencies"):
        for nome, valor in (pkg.get(secao) or {}).items():
            if not isinstance(valor, str):
                continue
            m = padrao_dep.search(valor)
            if m:
                repo_dep = m.group(1)
                tag = m.group(2) or "?"
                deps[repo_dep] = tag
    return deps


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pasta", default=PASTA_PADRAO, help=f"Pasta com os repositorios clonados (padrao: {PASTA_PADRAO})")
    parser.add_argument("--owner", default=OWNER_PADRAO, help=f"Owner/organizacao do GitHub (padrao: {OWNER_PADRAO})")
    parser.add_argument("--projeto", help="Filtrar apenas um projeto especifico")
    args = parser.parse_args()

    pasta_base = Path(args.pasta)
    if not pasta_base.is_dir():
        print(f"Erro: pasta '{pasta_base}' nao encontrada.")
        sys.exit(1)

    padrao_dep = re.compile(
        rf"github\.com[:/]{args.owner}/([^/#]+)(?:\.git)?(?:#(.+))?$",
        re.IGNORECASE,
    )

    projetos: dict[str, dict] = {}

    for pasta in sorted(pasta_base.iterdir()):
        pkg_path = pasta / "package.json"
        if not pasta.is_dir() or not pkg_path.exists():
            continue
        pkg = carregar_package_json(pkg_path)
        if pkg is None:
            continue
        nome_projeto = pasta.name
        deps = extrair_dependencias_internas(pkg, padrao_dep)
        projetos[nome_projeto] = {
            "package_name": pkg.get("name", nome_projeto),
            "deps": deps,
        }

    if args.projeto:
        if args.projeto not in projetos:
            print(f"Projeto '{args.projeto}' nao encontrado ou nao possui package.json em {pasta_base}.")
            return
        projetos = {args.projeto: projetos[args.projeto]}

    # Mapa reverso: quem consome cada projeto
    consumido_por: dict[str, list[str]] = defaultdict(list)
    for projeto, info in projetos.items():
        for dep in info["deps"]:
            consumido_por[dep].append(projeto)

    print(f"Projetos locais com package.json analisados em '{pasta_base}': {len(projetos)}\n")

    print("=" * 70)
    print("DEPENDENCIAS INTERNAS (projeto -> depende de)")
    print("=" * 70)
    for projeto in sorted(projetos):
        deps = projetos[projeto]["deps"]
        if not deps:
            continue
        print(f"\n{projeto}:")
        for dep, tag in sorted(deps.items()):
            existe_local = f" (nao existe em {pasta_base})" if dep not in projetos else ""
            print(f"  -> {dep} @ {tag}{existe_local}")

    print("\n" + "=" * 70)
    print("CONSUMIDORES (projeto <- quem depende dele)")
    print("=" * 70)
    for projeto in sorted(consumido_por):
        consumidores = sorted(set(consumido_por[projeto]))
        print(f"\n{projeto} e usado por {len(consumidores)} projeto(s):")
        for c in consumidores:
            tag = projetos[c]["deps"][projeto]
            print(f"  <- {c} (pede @ {tag})")

    # Deteccao de dependencia mutua direta (A depende de B e B depende de A)
    print("\n" + "=" * 70)
    print("POSSIVEIS DEPENDENCIAS CIRCULARES DIRETAS (A <-> B)")
    print("=" * 70)
    encontrado_ciclo = False
    for projeto, info in projetos.items():
        for dep in info["deps"]:
            if dep in projetos and projeto in projetos[dep]["deps"]:
                if projeto < dep:  # evita imprimir o par duas vezes
                    print(f"  {projeto} <-> {dep}")
                    encontrado_ciclo = True
    if not encontrado_ciclo:
        print("  Nenhuma encontrada.")

    # Resumo: projetos mais dependidos
    print("\n" + "=" * 70)
    print("RANKING - projetos mais usados internamente")
    print("=" * 70)
    ranking = sorted(consumido_por.items(), key=lambda x: -len(set(x[1])))
    for projeto, consumidores in ranking[:20]:
        print(f"  {projeto}: {len(set(consumidores))} consumidor(es)")


if __name__ == "__main__":
    main()
