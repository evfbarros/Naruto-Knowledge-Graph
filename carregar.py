import csv
from pathlib import Path
from kg import KnowledgeGraph

#converte os textos das propriedades para um dicionario
def converter_propriedades(string):
    propriedades = {}
    
    if string == "":
        return propriedades
    
    for parte in string.split(";"):
        chave, valor = parte.split("=")
        propriedades[chave] = valor
        
    return propriedades

#carrega o grafo, primeiro os nos e dps as relacoes
def carregar_grafo(pasta=None):
    pasta = Path(pasta) if pasta is not None else Path(__file__).resolve().parent / "dados"
    kg = KnowledgeGraph()
    
    with open(f"{pasta}/nos.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            kg.adicionar_no(linha["nome"], linha["tipo"], converter_propriedades(linha["propriedades"]))
            
    with open(f"{pasta}/relacoes.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            kg.adicionar_relacao(linha["origem"], linha["relacao"], linha["destino"])
    
    return kg

