# Knowledge Graph de Naruto
Projeto de Algoritmos e Estruturas de Dados: Naruto clássico e Shippuden.

## Como executar
Python 3.10+; no terminal da pasta do projeto:
```sh
python -m pip install -r requirements.txt
python main.py
python -m unittest testes -v
```
A opção 9 gera e abre `naruto.html`; `python visualizar.py` também gera o HTML. A classe própria usa dicionários e listas de adjacência; Pyvis apenas desenha e NetworkX apenas valida os algoritmos nos testes.

- `dados/`: nós, propriedades e triplas em CSV (103 nós, 288 relações).
- `kg.py`: estrutura, operações, BFS, hubs e distâncias.
- `carregar.py`: leitura; `consultas.py`: inferência, genealogia e graus.
- `main.py`: menu; `visualizar.py`: visualização; `testes.py`: validação.
- `templates/`: estilos CSS e interações JavaScript, incorporados ao HTML gerado.
- `docs/`: `Relatorio Knowledge Graph Naruto.pdf` (relatório acadêmico).

As alterações feitas no menu são em memória e não alteram os CSVs. As relações representam diferentes momentos da história; inferência por requisitos e genealogia por clãs são aproximações, não prova de habilidade ou parentesco direto. Para distâncias, o grafo é percorrido nos dois sentidos; o filtro de caminho pode evitar vilas, clãs e times.
