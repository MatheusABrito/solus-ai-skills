"""
sincronizar_dependencias.py

Detecta vinculos entre projetos locais onde branches foram criadas para um chamado,
atualiza o package.json do consumidor para apontar para a branch remota do GitHub
(formato: "https://github.com/solussaude/<repo>#<branch>"),
executa "yarn", commita com ":package: chore: atualizando dependencias" e realiza o push.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PASTA_PADRAO = r"C:\_git" if Path(r"C:\_git").is_dir() else r"C:\GitHub"
OWNER_PADRAO = "solussaude"
MENSAGEM_COMMIT_PADRAO = ":package: chore: atualizando dependencias"


def rodar(comando: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        comando,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def obter_branch_atual(pasta: Path) -> str | None:
    res = rodar(["git", "branch", "--show-current"], cwd=pasta)
    if res.returncode == 0:
        return res.stdout.strip()
    return None


def atualizar_dep_no_package_json(caminho_pkg: Path, dep_nome: str, branch_dep: str, owner: str) -> bool:
    if not caminho_pkg.is_file():
        return False

    with open(caminho_pkg, "r", encoding="utf-8-sig") as f:
        conteudo = f.read()

    padrao = re.compile(
        rf'("{re.escape(dep_nome)}"\s*:\s*")[^"]+(")',
        re.IGNORECASE
    )

    nova_url = f"https://github.com/{owner}/{dep_nome}#{branch_dep}"
    novo_conteudo, substituicoes = padrao.subn(rf'\g<1>{nova_url}\g<2>', conteudo)

    if substituicoes > 0 and novo_conteudo != conteudo:
        with open(caminho_pkg, "w", encoding="utf-8-sig", newline="") as f:
            f.write(novo_conteudo)
        return True
    return False


def sincronizar_dependencias(
    pasta_base: Path,
    trecho: str,
    owner: str = OWNER_PADRAO,
    dry_run: bool = False,
    auto_push: bool = True
):
    # Importa funcoes de listar_branches
    sys.path.insert(0, str(Path(__file__).parent))
    try:
        import listar_branches
    except ImportError:
        print("[erro] Nao foi possivel importar listar_branches.py", file=sys.stderr)
        return

    print(f"\nBuscando branches com \"{trecho}\" em '{pasta_base}'...")
    repos = listar_branches.obter_repos_locais(pasta_base, owner)
    encontrados = listar_branches.buscar_branches(repos, trecho)

    if not encontrados:
        print("Nenhuma branch encontrada.")
        return

    # Mapeia cada repo para a branch encontrada
    branches_por_repo = {item["repo"]: item["branch"] for item in encontrados}
    repos_por_nome = {r["nome"]: r for r in repos}
    repos_encontrados = [repos_por_nome[item["repo"]] for item in encontrados if item["repo"] in repos_por_nome]

    vinculos = listar_branches.verificar_vinculos_entre_encontrados(repos_encontrados, owner)
    if not vinculos:
        print("Nenhum vinculo de package.json encontrado entre os repositorios afetados.")
        return

    print(f"\nVinculos encontrados ({len(vinculos)}):")
    for v in vinculos:
        print(f"  - Consumidor '{v['de']}' depende de '{v['para']}' (atualmente @ {v['tag']})")

    for v in vinculos:
        consumidor_nome = v["de"]
        dep_nome = v["para"]
        branch_dep = branches_por_repo.get(dep_nome)

        if not branch_dep:
            continue

        pasta_consumidor = pasta_base / consumidor_nome
        caminho_pkg = pasta_consumidor / "package.json"

        # Verifica se o consumidor esta na mesma branch ou possui branch com o trecho
        branch_consumidor = obter_branch_atual(pasta_consumidor)
        print(f"\n--- Processando Consumidor: {consumidor_nome} (branch atual: {branch_consumidor}) ---")

        print(f"-> Atualizando {dep_nome} no package.json para apontar para branch '{branch_dep}'...")
        if dry_run:
            print(f"[dry-run] Atualizaria {caminho_pkg} para https://github.com/{owner}/{dep_nome}#{branch_dep}")
            continue

        alterado = atualizar_dep_no_package_json(caminho_pkg, dep_nome, branch_dep, owner)
        if alterado:
            print("  [OK] package.json atualizado com sucesso!")
        else:
            print("  [INFO] package.json ja estava atualizado com essa URL.")

        # Executa yarn
        print("-> Executando 'yarn' para sincronizar lockfile e dependencias...")
        res_yarn = rodar(["yarn"], cwd=pasta_consumidor)
        if res_yarn.returncode == 0:
            print("  [OK] 'yarn' executado com sucesso.")
        else:
            print(f"  [AVISO] 'yarn' retornou codigo {res_yarn.returncode}. Verifique se ha processos bloqueando node_modules.")
            if "EBUSY" in res_yarn.stderr or "EBUSY" in res_yarn.stdout:
                print("  [DICA] Feche o RAD Studio/Delphi (bds.exe) se houver erro de arquivo bloqueado (EBUSY).")

        # Verifica se houve alteracao no package.json ou yarn.lock para commitar
        res_diff = rodar(["git", "diff", "--name-only", "package.json", "yarn.lock"], cwd=pasta_consumidor)
        arquivos_alterados = [f.strip() for f in res_diff.stdout.splitlines() if f.strip()]

        if arquivos_alterados:
            print(f"-> Arquivos modificados para commit: {', '.join(arquivos_alterados)}")
            print(f"-> Commitando com mensagem: '{MENSAGEM_COMMIT_PADRAO}'...")
            rodar(["git", "add", "package.json", "yarn.lock"], cwd=pasta_consumidor)
            res_commit = rodar(["git", "commit", "-m", MENSAGEM_COMMIT_PADRAO], cwd=pasta_consumidor)
            if res_commit.returncode == 0:
                print("  [OK] Commit realizado com sucesso!")
            else:
                print(f"  [AVISO] Falha no commit: {res_commit.stderr.strip() or res_commit.stdout.strip()}")

            if auto_push and branch_consumidor:
                print(f"-> Realizando push para origin/{branch_consumidor}...")
                res_push = rodar(["git", "push", "origin", branch_consumidor], cwd=pasta_consumidor)
                if res_push.returncode == 0:
                    print("  [OK] Push realizado com sucesso!")
                else:
                    print(f"  [AVISO] Falha no push: {res_push.stderr.strip() or res_push.stdout.strip()}")
        else:
            print("-> Nenhuma alteracao pendente no package.json / yarn.lock para commitar.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--titulo", required=True, help="Trecho do chamado ou nome da branch (ex: 567.894)")
    parser.add_argument("--pasta", default=PASTA_PADRAO, help=f"Pasta base dos repositorios (padrao: {PASTA_PADRAO})")
    parser.add_argument("--owner", default=OWNER_PADRAO, help=f"Owner do GitHub (padrao: {OWNER_PADRAO})")
    parser.add_argument("--dry-run", action="store_true", help="Apenas simula as alteracoes sem gravar nem commitar")
    parser.add_argument("--no-push", action="store_true", help="Nao executa git push apos o commit")
    args = parser.parse_args()

    sincronizar_dependencias(
        pasta_base=Path(args.pasta),
        trecho=args.titulo,
        owner=args.owner,
        dry_run=args.dry_run,
        auto_push=not args.no_push,
    )


if __name__ == "__main__":
    main()
