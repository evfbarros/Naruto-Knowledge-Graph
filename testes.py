import unittest
import csv
from pathlib import Path
import networkx as nx
from carregar import carregar_grafo
from kg import KnowledgeGraph
from consultas import consultar_jutsu, ancestrais, descendentes, ancestral_comum, graus, similares


class TestesGrafo(unittest.TestCase):
    def setUp(self):
        self.kg = carregar_grafo()
        self.nx = nx.DiGraph()
        self.nx.add_nodes_from(self.kg.nos)
        self.nx.add_edges_from((o, d) for o in self.kg.adj for _, d in self.kg.adj[o])

    def test_base(self):
        self.assertEqual(len(self.kg.nos), 91)
        self.assertEqual(sum(map(len, self.kg.adj.values())), 244)
        self.assertEqual(sum(e+s for _, e, s in graus(self.kg)), 488)
        saidas = {(o,r,d) for o in self.kg.adj for r,d in self.kg.adj[o]}
        entradas = {(o,r,d) for d in self.kg.adj_rev for r,o in self.kg.adj_rev[d]}
        self.assertEqual(saidas, entradas)
        with open(Path(__file__).parent/'dados'/'relacoes.csv', encoding='utf-8') as f:
            linhas = [(x['origem'],x['relacao'],x['destino']) for x in csv.DictReader(f)]
        self.assertEqual(len(linhas), len(set(linhas)))
        self.assertEqual(set(linhas), saidas)

    def test_operacoes(self):
        k = KnowledgeGraph()
        k.adicionar_no('A','Personagem'); k.adicionar_no('B','Personagem')
        k.adicionar_relacao('A','R','B'); k.adicionar_relacao('A','S','B')
        k.adicionar_relacao('A','R','B')
        self.assertEqual(len(k.adj['A']), 2)
        self.assertEqual(k.consultar_relacao('R','B'), [('A','R','B')])
        with self.assertRaises(ValueError): k.adicionar_no('A','Personagem')
        with self.assertRaises(KeyError): k.adicionar_relacao('A','R','C')
        k.remover_relacao('A','R','B')
        k.adicionar_relacao('B','R','B')
        k.remover_no('B')
        self.assertEqual(k.consultar_no('A')['saindo'], [])
        self.assertEqual(k.adj_rev, {'A': []})
        with self.assertRaises(KeyError): k.consultar_no('B')

    def test_bfs_todos_pares(self):
        for dois in (False, True):
            g = self.nx.to_undirected() if dois else self.nx
            for a in g:
                dist = nx.single_source_shortest_path_length(g,a)
                for b in g:
                    caminho = self.kg.caminho(a,b,dois_sentidos=dois)
                    self.assertEqual(None if caminho is None else len(caminho), dist.get(b))

    def test_distancias(self):
        g = self.nx.to_undirected()
        for a in g:
            self.assertEqual(self.kg.distancias(a),dict(nx.single_source_shortest_path_length(g,a)))
        m = self.kg.metricas_distancia()
        self.assertEqual(m['diametro'],nx.diameter(g)); self.assertEqual(m['raio'],nx.radius(g))
        self.assertEqual(set(m['centro']),set(nx.center(g)))
        self.assertEqual(set(m['periferia']),set(nx.periphery(g)))
        self.kg.adicionar_no('Isolado','Personagem')
        with self.assertRaises(ValueError): self.kg.metricas_distancia()

    def test_consultas(self):
        req, usuarios, candidatos = consultar_jutsu(self.kg,'Amaterasu')
        self.assertEqual(req,['Sharingan']); self.assertEqual(usuarios,['Itachi','Sasuke'])
        self.assertIn('Kakashi', candidatos); self.assertNotIn('Naruto', candidatos)
        self.assertEqual(ancestral_comum(self.kg,'Naruto','Sasuke'), ['Hagoromo'])
        self.assertIn('Kaguya',ancestrais(self.kg,'Naruto'))
        self.assertIn('Naruto',descendentes(self.kg,'Ashura'))
        self.assertNotIn('Naruto',[n for n,_ in similares(self.kg,'Naruto')])
        self.assertTrue(all(0<=v<=1 for _,v in similares(self.kg,'Naruto')))

    def test_caminho_filtrado(self):
        self.assertEqual(len(self.kg.caminho('Naruto','Itachi',evitar=('Vila','Cla','Time'))),2)


if __name__ == '__main__':
    unittest.main()
