# Trab_Final_PAA
Este repositorio contem a implementação do trabalho de PAA abordando um algoritmo guloso e comparando com uma heuristica

1. Visao geral

Este projeto implementa uma ferramenta para avaliar a instalacao de roteadores Wi-Fi em ambientes representados por grafos. 
Cada ambiente fisico, como sala, corredor, apartamento, laboratorio ou area aberta, vira um vertice. 
Duas areas recebem uma aresta quando um roteador instalado em uma delas consegue cobrir a outra, considerando distancia fisica e atenuacao do sinal.

O objetivo computacional é encontrar um conjunto dominante no grafo: 
um subconjunto de vertices onde serão instalados roteadores, de forma que todos os vertices estejam cobertos diretamente ou por algum vizinho.

Em termos praticos:
        - Vertice: ambiente onde um roteador pode ser instalado.
        - Aresta: possibilidade de cobertura entre dois ambientes.
        - Peso da aresta: distancia efetiva do sinal, em metros.
        - Conjunto dominante: conjunto de ambientes escolhidos para receber roteadores.

2. Como executar
Na pasta `Trabalho_final_PAA`, execute:
python main.py

Dependencias usadas pelo projeto:
        - `tkinter`: interface desktop.
        - `networkx`: manipulacao e layout do grafo.
        - `matplotlib`: exibicao 2D do grafo.
        - `plotly`: visualizacao 3D.
        - `scipy` é opcional: Visa melhorar o funcionamento do layout `kamada_kawai_layout` do NetworkX. Se nao estiver instalado, o projeto usa `spring_layout` como fallback.
