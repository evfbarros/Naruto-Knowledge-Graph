import csv
from pathlib import Path

from kg import KnowledgeGraph


def converter_propriedades(string):
    propriedades = {}

    if string == "":
        return propriedades

    for parte in string.split(";"):
        chave, valor = parte.split("=")
        propriedades[chave] = valor

    return propriedades


def carregar_grafo(pasta=None):
    if pasta is None:
        pasta = Path(__file__).resolve().parent / "dados"
    else:
        pasta = Path(pasta)

    kg = KnowledgeGraph()

    with (pasta / "nos.csv").open(encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            propriedades = converter_propriedades(linha["propriedades"])
            kg.adicionar_no(linha["nome"], linha["tipo"], propriedades)

    with (pasta / "relacoes.csv").open(encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            kg.adicionar_relacao(linha["origem"], linha["relacao"], linha["destino"])

    return kg
