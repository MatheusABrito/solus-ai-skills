"""
Localiza, entre os repositorios GitHub ja clonados localmente, as branches
remotas cujo nome contenha um trecho de titulo informado.

Como funciona (sem precisar do GitHub CLI):
    Para cada subpasta de --pasta (padrao: C:\\GitHub) que for um repositorio
    git com remoto "origin" apontando para "github.com/<owner>/...", roda
    `git ls-remote --heads <url>` (usa as credenciais ja configuradas no Git,
    as mesmas usadas em `git fetch`/`git pull`) e procura, no nome das
    branches remotas, o trecho informado.

    Isso e mais confiavel neste ambiente do que usar o GitHub CLI (`gh`),
    que pode nao estar instalado/autenticado na maquina.

Opcional: se o `gh` estiver instalado e autenticado, o script tambem tenta
indicar se cada branch encontrada tem um Pull Request associado (aberto,
fechado ou mesclado) ou se e so uma branch "solta" (sem PR).

Uso:
    python listar_branches.py
    python listar_branches.py --titulo "561.507"
    python listar_branches.py --titulo "561.507" --pasta "C:\\GitHub" --owner solussaude
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PASTA_PADRAO = r"C:\_git" if Path(r"C:\_git").is_dir() else r"C:\GitHub"
OWNER_PADRAO = "solussaude"
MAX_PARALELISMO = 16


def _padrao_dependencia(owner: str) -> re.Pattern:
    return re.compile(rf"github\.com[:/]{owner}/([^/#]+)(?:\.git)?(?:#(.+))?$", re.IGNORECASE)

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def rodar(comando: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(
        comando,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        **kwargs,
    )


def obter_repos_locais(pasta_base: Path, owner: str) -> list[dict]:
    """Encontra subpastas que sao repositorios git com origin no owner informado."""
    repos = []
    for item in sorted(pasta_base.iterdir()):
        if not item.is_dir() or not (item / ".git").exists():
            continue
        resultado = rodar(["git", "-C", str(item), "remote", "get-url", "origin"])
        if resultado.returncode != 0:
            continue
        url = resultado.stdout.strip()
        if f"github.com/{owner}/" in url.lower() or f"github.com:{owner}/".lower() in url.lower():
            nome_repo = item.name
            repos.append({"nome": nome_repo, "pasta": item, "url": url})
    return repos


def _consultar_repo(repo: dict, trecho_normalizado: str) -> tuple[str, list[dict]]:
    """Roda 'git ls-remote --heads' em UM repo e retorna (nome_repo, avisos_ou_branches)."""
    resultado = rodar(["git", "ls-remote", "--heads", repo["url"]])
    if resultado.returncode != 0:
        return repo["nome"], []

    encontrados = []
    for linha in (resultado.stdout or "").splitlines():
        if not linha.strip():
            continue
        commit, ref = linha.split("\t")
        branch = ref.removeprefix("refs/heads/")
        if trecho_normalizado in branch.lower():
            encontrados.append({"repo": repo["nome"], "branch": branch, "commit": commit})
    return repo["nome"], encontrados


def buscar_branches(repos: list[dict], trecho: str) -> list[dict]:
    """Roda 'git ls-remote --heads' em paralelo em todos os repos e filtra pelo trecho."""
    trecho_normalizado = trecho.strip().lower()
    encontrados: list[dict] = []
    concluidos = 0

    with ThreadPoolExecutor(max_workers=MAX_PARALELISMO) as executor:
        futuros = {
            executor.submit(_consultar_repo, repo, trecho_normalizado): repo
            for repo in repos
        }
        for futuro in as_completed(futuros):
            concluidos += 1
            print(f"  [{concluidos}/{len(repos)}] verificado", end="\r")
            _, achados = futuro.result()
            encontrados.extend(achados)

    print(" " * 30, end="\r")
    return encontrados


def status_pr_via_gh(repo: str, branch: str, owner: str) -> str | None:
    """Melhor esforco: se 'gh' estiver disponivel, descobre o estado do PR da branch."""
    if not shutil.which("gh"):
        return None
    resultado = rodar([
        "gh", "pr", "list",
        "--repo", f"{owner}/{repo}",
        "--head", branch,
        "--state", "all",
        "--json", "number,state,url",
    ])
    if resultado.returncode != 0:
        return None
    try:
        dados = json.loads(resultado.stdout)
    except json.JSONDecodeError:
        return None
    if not dados:
        return "sem PR"
    partes = [f"#{pr['number']} ({pr['state']}) - {pr['url']}" for pr in dados]
    return ", ".join(partes)


def verificar_vinculos_entre_encontrados(repos_encontrados: list[dict], owner: str) -> list[dict]:
    """Verifica, apenas entre os repos onde a branch foi encontrada, se o
    package.json de um referencia outro (dependencia direta via package.json)."""
    padrao = _padrao_dependencia(owner)
    nomes = {r["pasta"].name: r["pasta"] for r in repos_encontrados}
    vinculos = []

    for nome, pasta in nomes.items():
        pkg_path = pasta / "package.json"
        if not pkg_path.exists():
            continue
        try:
            with open(pkg_path, "r", encoding="utf-8-sig") as f:
                pkg = json.load(f)
        except Exception:
            continue

        for secao in ("dependencies", "devDependencies"):
            for dep_nome, dep_valor in (pkg.get(secao) or {}).items():
                if not isinstance(dep_valor, str):
                    continue
                m = padrao.search(dep_valor)
                if not m:
                    continue
                repo_referenciado = m.group(1)
                tag = m.group(2) or "?"
                if repo_referenciado in nomes and repo_referenciado != nome:
                    vinculos.append({
                        "de": nome,
                        "para": repo_referenciado,
                        "tag": tag,
                        "secao": secao,
                    })
    return vinculos


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--titulo", help="Trecho do titulo/nome da branch a ser buscado")
    parser.add_argument("--pasta", default=PASTA_PADRAO, help=f"Pasta com os repositorios clonados (padrao: {PASTA_PADRAO})")
    parser.add_argument("--owner", default=OWNER_PADRAO, help=f"Owner/organizacao do GitHub (padrao: {OWNER_PADRAO})")
    parser.add_argument("--sincronizar-deps", action="store_true", help="Atualiza package.json dos consumidores apontando para a branch remota, roda yarn, commita (:package: chore: atualizando dependencias) e realiza push")
    args = parser.parse_args()

    trecho = args.titulo
    if not trecho:
        trecho = input("Digite o trecho do titulo que deseja buscar: ").strip()
    if not trecho:
        print("Nenhum trecho informado. Encerrando.")
        sys.exit(1)

    pasta_base = Path(args.pasta)
    if not pasta_base.is_dir():
        print(f"Erro: pasta '{pasta_base}' nao encontrada.")
        sys.exit(1)

    print(f"\nProcurando repositorios de '{args.owner}' em '{pasta_base}'...")
    repos = obter_repos_locais(pasta_base, args.owner)
    print(f"{len(repos)} repositorio(s) encontrado(s). Buscando branches com \"{trecho}\" no nome...\n")

    encontrados = buscar_branches(repos, trecho)

    if not encontrados:
        print("Nenhuma branch encontrada com esse trecho no nome.")
        return

    print(f"{len(encontrados)} branch(es) encontrada(s):\n")
    for item in encontrados:
        status = status_pr_via_gh(item["repo"], item["branch"], args.owner)
        print(f"- Repositorio: {item['repo']}")
        print(f"  Branch: {item['branch']}")
        print(f"  Commit: {item['commit']}")
        if status is not None:
            print(f"  Pull Request: {status}")
        print()

    repos_por_nome = {r["nome"]: r for r in repos}
    repos_encontrados = [repos_por_nome[item["repo"]] for item in encontrados if item["repo"] in repos_por_nome]

    print("=== Vinculos de package.json ENTRE os repositorios encontrados acima ===\n")
    vinculos = verificar_vinculos_entre_encontrados(repos_encontrados, args.owner)
    if not vinculos:
        print("Nenhum vinculo direto (package.json) encontrado entre esses repositorios.")
    else:
        for v in vinculos:
            print(f"- {v['de']} depende de {v['para']} @ {v['tag']} ({v['secao']})")

    if args.sincronizar_deps and vinculos:
        print("\n=== Sincronizando dependencias nos consumidores ===")
        try:
            import sincronizar_dependencias
            sincronizar_dependencias.sincronizar_dependencias(
                pasta_base=pasta_base,
                trecho=trecho,
                owner=args.owner,
                dry_run=False,
                auto_push=True
            )
        except Exception as err:
            print(f"[aviso] Falha ao sincronizar dependencias: {err}")


if __name__ == "__main__":
    main()
