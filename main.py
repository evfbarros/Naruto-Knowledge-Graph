import webbrowser
from pathlib import Path

from carregar import carregar_grafo, converter_propriedades
from visualizar import gerar_html

MENU = """
1 - Consultar nó            5 - Adicionar nó
2 - Consultar relação       6 - Adicionar relação
3 - Caminho entre dois nós  7 - Remover nó
4 - Hubs                    8 - Remover relação
9 - Abrir o grafo (HTML)    10 - Distâncias (diâmetro, centro)
0 - Sair
"""


def ler_no(kg, pergunta):
    """Lê um nome e devolve o nome do jeito que está no grafo (ignora maiúsculas)."""
    texto = input(pergunta).strip()
    for nome in kg.nos:
        if nome.lower() == texto.lower():
            return nome
    return texto

if __name__ == "__main__":
    kg = carregar_grafo()
    print(f"Grafo carregado: {len(kg.nos)} nós")

    while True:
        print(MENU)
        opcao = input("Opcao: ").strip()

        try:
            if opcao == "0":
                print("Saindo")
                break

            elif opcao == "1":
                nome = ler_no(kg, "Nome do nó: ")
                info = kg.consultar_no(nome)

                print(f"\n{nome} ({info['tipo']})")
                for chave, valor in info["propriedades"].items():
                    print(f"  {chave}: {valor}")

                print("Saindo:")
                for rel, dest in info["saindo"]:
                    print(f"  -[{rel}]-> {dest}")

                print("Chegando:")
                for rel, orig in info["chegando"]:
                    print(f"  <-[{rel}]- {orig}")

            elif opcao == "2":
                relacao = input("Relação (ex.: MEMBRO_DE): ").strip().upper()
                destino = ler_no(kg, "Destino (Enter para todos): ")
                if destino == "":
                    destino = None

                triplas = kg.consultar_relacao(relacao, destino)
                if not triplas:
                    print("Nenhuma relação encontrada")
                for origem, rel, dest in triplas:
                    print(f"  {origem} -[{rel}]-> {dest}")

            elif opcao == "3":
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
                    for de, rel, para in passos:
                        if de == atual:   # andou a favor da seta
                            texto += f" -[{rel}]-> {para}"
                            atual = para
                        else:             # andou contra a seta
                            texto += f" <-[{rel}]- {de}"
                            atual = de
                    print(texto)
                    print(f"({len(passos)} passos)")

            elif opcao == "4":
                k = input("Quantos hubs? (Enter = 5): ").strip()
                if k and not k.isdigit():
                    print("Digite um número inteiro")
                    continue
                k = int(k) if k else 5

                for posicao, (nome, grau) in enumerate(kg.hubs(k), start=1):
                    print(f"  {posicao}. {nome} (grau {grau})")

            elif opcao == "5":
                nome = input("Nome do nó: ").strip()
                tipo = input("Tipo (ex.: Personagem): ").strip()
                texto = input("Propriedades (ex.: rank=Jonin;vila=Konoha, Enter para nenhuma): ").strip()
                if texto and any(parte.count("=") != 1 for parte in texto.split(";")):
                    print("Formato inválido: use chave=valor;chave=valor")
                    continue

                kg.adicionar_no(nome, tipo, converter_propriedades(texto))
                print(f"Nó {nome} adicionado ({len(kg.nos)} nós no grafo)")

            elif opcao == "6":
                origem = ler_no(kg, "Origem: ")
                relacao = input("Relação: ").strip().upper()
                destino = ler_no(kg, "Destino: ")

                if (relacao, destino) in kg.adj.get(origem, []):
                    print("Essa relação já existe")
                else:
                    kg.adicionar_relacao(origem, relacao, destino)
                    print(f"Relação {origem} -[{relacao}]-> {destino} adicionada")

            elif opcao == "7":
                nome = ler_no(kg, "Nome do nó: ")
                kg.remover_no(nome)
                print(f"Nó {nome} removido, junto com as relações dele")

            elif opcao == "8":
                origem = ler_no(kg, "Origem: ")
                relacao = input("Relação: ").strip().upper()
                destino = ler_no(kg, "Destino: ")

                kg.remover_relacao(origem, relacao, destino)
                print(f"Relação {origem} -[{relacao}]-> {destino} removida")

            elif opcao == "9":
                gerar_html(kg)
                webbrowser.open(Path("naruto.html").resolve().as_uri())

            elif opcao == "10":
                nome = ler_no(kg, "Nó para ver as distâncias (Enter para pular): ")
                if nome:
                    dist = kg.distancias(nome)
                    print(f"Excentricidade de {nome}: {max(dist.values())}")
                    mais_longe = [n for n in dist if dist[n] == max(dist.values())]
                    print(f"Mais distantes dele: {', '.join(mais_longe)}")

                m = kg.metricas_distancia()
                print(f"Diâmetro: {m['diametro']}  (maior distância entre dois nós)")
                print(f"Raio: {m['raio']}  (menor excentricidade)")
                print(f"Centro: {', '.join(m['centro'])}")
            else:
                print("Opcao invalida")

        except (KeyError, ValueError) as erro:
            print(f"Erro: {erro}")
