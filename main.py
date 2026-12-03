import os
import webbrowser
from pathlib import Path

from carregar import carregar_grafo, converter_propriedades
from consultas import (
    ancestral_comum,
    ancestrais,
    consultar_jutsu,
    descendentes,
    graus,
)

MENU = """
--- Grafo ---
1 - Consultar
2 - Adicionar
3 - Remover

--- Algoritmos ---
4 - Caminho entre dois nós
5 - Hubs (graus de entrada e saída)
6 - Distâncias (diâmetro, raio, centro)

--- Consultas sobre Naruto ---
7 - Quem pode usar um jutsu
8 - Genealogia

9 - Abrir o grafo (HTML)
0 - Sair
"""


def ler_no(kg, pergunta):
    texto = input(pergunta).strip()
    for nome in kg.nos:
        if nome.lower() == texto.lower():
            return nome
    return texto


def escolher_no_ou_relacao(acao):
    print(f"\n{acao}:  1 - Nó   2 - Relação   0 - Voltar")
    escolha = input("Opção: ").strip()
    if escolha == "1":
        return "no"
    if escolha == "2":
        return "relacao"
    if escolha != "0":
        print("Opção inválida")
    return None


def consultar_no(kg):
    nome = ler_no(kg, "Nome do nó: ")
    informacoes = kg.consultar_no(nome)

    print(f"\n{nome} ({informacoes['tipo']})")
    for chave, valor in informacoes["propriedades"].items():
        print(f"  {chave}: {valor}")

    print("Saindo:")
    if not informacoes["saindo"]:
        print("  (nenhuma)")
    for relacao, destino in informacoes["saindo"]:
        print(f"  -[{relacao}]-> {destino}")

    print("Chegando:")
    if not informacoes["chegando"]:
        print("  (nenhuma)")
    for relacao, origem in informacoes["chegando"]:
        print(f"  <-[{relacao}]- {origem}")


def consultar_relacao(kg):
    relacao = input("Relação (ex.: MEMBRO_DE): ").strip().upper()
    destino = ler_no(kg, "Destino (Enter para todos): ")
    if destino == "":
        destino = None

    triplas = kg.consultar_relacao(relacao, destino)
    if not triplas:
        print("Nenhuma relação encontrada")
    for origem, tipo_relacao, alvo in triplas:
        print(f"  {origem} -[{tipo_relacao}]-> {alvo}")


def adicionar_no(kg):
    nome = input("Nome do nó: ").strip()
    tipo = input("Tipo (ex.: Personagem): ").strip()
    texto = input("Propriedades (ex.: rank=Jonin;vila=Konoha, Enter para nenhuma): ").strip()
    if texto and any(parte.count("=") != 1 for parte in texto.split(";")):
        print("Formato inválido: use chave=valor;chave=valor")
        return

    kg.adicionar_no(nome, tipo, converter_propriedades(texto))
    print(f"Nó {nome} adicionado ({len(kg.nos)} nós no grafo)")


def adicionar_relacao(kg):
    origem = ler_no(kg, "Origem: ")
    relacao = input("Relação: ").strip().upper()
    destino = ler_no(kg, "Destino: ")

    if (relacao, destino) in kg.adj.get(origem, []):
        print("Essa relação já existe")
    else:
        kg.adicionar_relacao(origem, relacao, destino)
        print(f"Relação {origem} -[{relacao}]-> {destino} adicionada")


def remover_no(kg):
    nome = ler_no(kg, "Nome do nó: ")
    kg.remover_no(nome)
    print(f"Nó {nome} removido, junto com as relações dele")


def remover_relacao(kg):
    origem = ler_no(kg, "Origem: ")
    relacao = input("Relação: ").strip().upper()
    destino = ler_no(kg, "Destino: ")

    kg.remover_relacao(origem, relacao, destino)
    print(f"Relação {origem} -[{relacao}]-> {destino} removida")


def mostrar_caminho(kg):
    origem = ler_no(kg, "Origem: ")
    destino = ler_no(kg, "Destino: ")
    atalho = input("Pode passar por Vila/Clã/Time? (s/N): ").strip().lower()
    if atalho == "s":
        passos = kg.caminho(origem, destino)
    else:
        passos = kg.caminho(origem, destino, evitar=("Vila", "Cla", "Time"))

    if passos is None:
        print(f"Não há caminho entre {origem} e {destino}")
    elif passos == []:
        print("Origem e destino são o mesmo nó")
    else:
        texto = origem
        atual = origem
        for inicio, relacao, fim in passos:
            if inicio == atual:
                texto += f" -[{relacao}]-> {fim}"
                atual = fim
            else:
                texto += f" <-[{relacao}]- {inicio}"
                atual = inicio
        print(texto)
        unidade = "relação" if len(passos) == 1 else "relações"
        print(f"Distância: {len(passos)} {unidade}")


def mostrar_hubs(kg):
    k = input("Quantos hubs? (Enter = 5): ").strip()
    if k and not k.isdigit():
        print("Digite um número inteiro")
        return
    k = int(k) if k else 5

    entrada_saida = {nome: (entrada, saida) for nome, entrada, saida in graus(kg)}
    for posicao, (nome, grau) in enumerate(kg.hubs(k), start=1):
        entrada, saida = entrada_saida[nome]
        print(f"  {posicao}. {nome}: grau {grau} (entrada {entrada}, saída {saida})")

    total_entrada = sum(e for e, _ in entrada_saida.values())
    total_saida = sum(s for _, s in entrada_saida.values())
    print(f"Soma das entradas = {total_entrada}; soma das saídas = {total_saida}")
    print(f"Soma dos graus = {total_entrada + total_saida} = 2 x {total_entrada} arestas")


def mostrar_distancias(kg):
    nome = ler_no(kg, "Nó para ver as distâncias (Enter para pular): ")
    if nome:
        distancias = kg.distancias(nome)
        maior = max(distancias.values())
        print(f"Excentricidade de {nome}: {maior}")
        mais_longe = [n for n in distancias if distancias[n] == maior]
        print(f"Mais distantes dele: {', '.join(mais_longe)}")

    metricas = kg.metricas_distancia()
    print(f"Diâmetro: {metricas['diametro']}  (maior distância entre dois nós)")
    print(f"Raio: {metricas['raio']}  (menor excentricidade)")
    print(f"Centro: {', '.join(metricas['centro'])}")
    print(f"Periferia: {', '.join(metricas['periferia'])}")


def abrir_grafo(kg):
    from visualizar import gerar_html
    gerar_html(kg)
    webbrowser.open(Path("naruto.html").resolve().as_uri())


def mostrar_jutsu(kg):
    nome = ler_no(kg, "Jutsu: ")
    requisitos, confirmados, candidatos = consultar_jutsu(kg, nome)
    print("Requisitos cadastrados:", ", ".join(requisitos) or "(nenhum)")
    print("Usuários registrados:", ", ".join(confirmados) or "(nenhum)")
    print("Compatíveis apenas com os requisitos cadastrados:", ", ".join(candidatos) or "(nenhum)")
    print("Compatibilidade não comprova domínio; a base não registra datas.")


def mostrar_genealogia(kg):
    nome = ler_no(kg, "Personagem: ")
    print("Ancestrais:", ", ".join(ancestrais(kg, nome)) or "(nenhum)")
    print("Descendentes:", ", ".join(descendentes(kg, nome)) or "(nenhum)")
    outro = ler_no(kg, "Outro personagem para ancestral comum (Enter para pular): ")
    if outro:
        print("Ancestral comum mais próximo:", ", ".join(ancestral_comum(kg, nome, outro)) or "(nenhum)")
    print("Linhagem aproximada por clãs; não indica gerações nem reencarnações.")


COM_SUBMENU = {
    "1": ("Consultar", consultar_no, consultar_relacao),
    "2": ("Adicionar", adicionar_no, adicionar_relacao),
    "3": ("Remover", remover_no, remover_relacao),
}

DIRETAS = {
    "4": mostrar_caminho,
    "5": mostrar_hubs,
    "6": mostrar_distancias,
    "7": mostrar_jutsu,
    "8": mostrar_genealogia,
    "9": abrir_grafo,
}


def pausar_e_limpar():
    input("\nPressione enter para prosseguir")
    os.system("cls" if os.name == "nt" else "clear")


def main():
    kg = carregar_grafo()
    print(f"Grafo carregado: {len(kg.nos)} nós")

    while True:
        print(MENU)
        opcao = input("Opção: ").strip()

        if opcao == "0":
            print("Saindo")
            break

        try:
            if opcao in COM_SUBMENU:
                acao, funcao_no, funcao_relacao = COM_SUBMENU[opcao]
                escolha = escolher_no_ou_relacao(acao)
                if escolha == "no":
                    funcao_no(kg)
                elif escolha == "relacao":
                    funcao_relacao(kg)
            elif opcao in DIRETAS:
                DIRETAS[opcao](kg)
            else:
                print("Opção inválida")

        except (KeyError, ValueError, ImportError) as erro:
            print(f"Erro: {erro}")

        pausar_e_limpar()


if __name__ == "__main__":
    main()
