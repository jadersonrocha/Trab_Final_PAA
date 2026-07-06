import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from desempenho import comparar_algoritmos
from services.ambiente_services import AmbienteService
from grafico.conversor import converter_ambiente_para_grafo
from algoritmos.baseline.dominante_guloso import dominante_guloso
from algoritmos.heuristica.busca_local import busca_local
from algoritmos.metaheuristica.grasp import grasp
from algoritmos.utils.cobertura import cobertura_detalhada
from interface.visualizacao_3d import abrir_visualizacao_3d

# ── Paleta ──────────────────────────────────────────────────
COR_BG       = "#f0f2f5"
COR_PAINEL   = "#dde1e7"
COR_AZUL     = "#0d6efd"
COR_VERDE    = "#198754"
COR_VERMELHO = "#dc3545"
COR_ROXO     = "#6f42c1"
COR_LARANJA  = "#fd7e14"
COR_CINZA    = "#6c757d"
COR_ESCURO   = "#343a40"
COR_BRANCO   = "#ffffff"

TIPOS_AREA = [
    "sala", "quarto", "cozinha", "banheiro",
    "apartamento", "corredor", "area_aberta",
    "laboratorio", "escada", "elevador",
]
LABEL_TIPOS = {
    "sala":        "Sala",
    "quarto":      "Quarto",
    "cozinha":     "Cozinha",
    "banheiro":    "Banheiro",
    "apartamento": "Apartamento",
    "corredor":    "Corredor",
    "area_aberta": "Area Aberta",
    "laboratorio": "Laboratorio",
    "escada":      "Escada",
    "elevador":    "Elevador",
}
TIPOS_AMBIENTE = ["Predio", "Universidade", "Hospital", "Personalizado"]


class JanelaPrincipal:

    def __init__(self, root):
        self.root = root
        self.root.title("Planejamento Inteligente de Cobertura Wi-Fi")
        self.root.geometry("1440x860")
        self.root.configure(bg=COR_BG)

        self.service             = AmbienteService()
        self.ambiente_atual      = None
        self.grafo_atual         = None
        self.conjunto_guloso     = None
        self.conjunto_heuristica = None
        self.conjunto_grasp      = None
        self._ultimo_conjunto    = None   # para re-render sem re-calcular

        self.var_tipo_ambiente = tk.StringVar(value="Personalizado")
        self.var_alcance       = tk.StringVar(value="15")
        self.var_andar_sel     = tk.StringVar(value="")
        self.var_tipo_area     = tk.StringVar(value=TIPOS_AREA[0])

        self._construir_layout()

    
    # LAYOUT PRINCIPAL
    def _construir_layout(self):
        # Painel esquerdo — controles
        self.frame_esq = tk.Frame(self.root, bg=COR_PAINEL, width=260, padx=10, pady=10)
        self.frame_esq.pack(side="left", fill="y")
        self.frame_esq.pack_propagate(False)

        # Painel central — grafo
        self.frame_centro = tk.Frame(self.root, bg=COR_BRANCO)
        self.frame_centro.pack(side="left", fill="both", expand=True)

        # Painel direito — resultados
        self.frame_dir = tk.Frame(self.root, bg="#f8f9fa", width=360, padx=10, pady=10)
        self.frame_dir.pack(side="right", fill="y")
        self.frame_dir.pack_propagate(False)

        self._painel_controles()
        self._painel_central()
        self._painel_resultados()

    
    # PAINEL ESQUERDO — CONTROLES    

    def _painel_controles(self):
        f = self.frame_esq

        # Rolagem interna para o painel esq
        canvas_scroll = tk.Canvas(f, bg=COR_PAINEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(f, orient="vertical", command=canvas_scroll.yview)
        self._frame_ctrl = tk.Frame(canvas_scroll, bg=COR_PAINEL)

        self._frame_ctrl.bind(
            "<Configure>",
            lambda e: canvas_scroll.configure(
                scrollregion=canvas_scroll.bbox("all")
            )
        )
        canvas_scroll.create_window((0, 0), window=self._frame_ctrl, anchor="nw")
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas_scroll.pack(side="left", fill="both", expand=True)

        fc = self._frame_ctrl  # alias

        # ── Cenario ──────────────────────────────────────
        self._secao(fc, "Cenario")
        for tipo in TIPOS_AMBIENTE:
            tk.Radiobutton(
                fc, text=tipo,
                variable=self.var_tipo_ambiente,
                value=tipo,
                bg=COR_PAINEL,
                activebackground=COR_PAINEL,
                command=self._on_tipo_ambiente,
                font=("Arial", 9),
            ).pack(anchor="w", padx=4)

        # ── Alcance ───────────────────────────────────────
        self._secao(fc, "Alcance do Roteador (m)")
        tk.Entry(fc, textvariable=self.var_alcance,
                 font=("Arial", 10)).pack(fill="x", padx=4, pady=(0, 2))

        #  Andar 
        self._secao(fc, "Ambientes Ativo")
        self.combo_andares = ttk.Combobox(
            fc, textvariable=self.var_andar_sel, state="readonly", font=("Arial", 9)
        )
        self.combo_andares.pack(fill="x", padx=4, pady=(0, 4))
        tk.Button(
            fc, text="+ Novo Andar",
            command=self._adicionar_andar,
            bg=COR_CINZA, fg="white",
            font=("Arial", 9, "bold"), relief="flat", cursor="hand2"
        ).pack(fill="x", padx=4, pady=2)

        #  Criar ambiente 
        self._secao(fc, "Criar Ambiente")

        # Dropdown de tipo
        tipo_frame = tk.Frame(fc, bg=COR_PAINEL)
        tipo_frame.pack(fill="x", padx=4, pady=(0, 4))
        self.combo_tipo_area = ttk.Combobox(
            tipo_frame,
            textvariable=self.var_tipo_area,
            values=[LABEL_TIPOS[t] for t in TIPOS_AREA],
            state="readonly",
            font=("Arial", 9),
            width=18,
        )
        self.combo_tipo_area.current(0)
        self.combo_tipo_area.pack(fill="x")

        tk.Button(
            fc, text="Adicionar",
            command=self._adicionar_area_selecionada,
            bg=COR_AZUL, fg="white",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2",
            pady=4
        ).pack(fill="x", padx=4, pady=2)

        # ── Acoes do grafo ────────────────────────────────
        self._secao(fc, "Grafo")
        tk.Button(fc, text="Converter para Grafo",
                  command=self._gerar_grafo,
                  bg=COR_ESCURO, fg="white",
                  font=("Arial", 9, "bold"), relief="flat", cursor="hand2",
                  pady=4).pack(fill="x", padx=4, pady=2)

        # ── Utilitarios ───────────────────────────────────
        self._secao(fc, "Utilitarios")
        tk.Button(fc, text="Ver Ambiente em 3D",
                  command=self._abrir_3d,
                  bg=COR_CINZA, fg="white",
                  font=("Arial", 9), relief="flat", cursor="hand2",
                  pady=3).pack(fill="x", padx=4, pady=2)
        tk.Button(fc, text="Limpar Tudo",
                  command=self._limpar,
                  bg="#adb5bd", fg="white",
                  font=("Arial", 9), relief="flat", cursor="hand2",
                  pady=3).pack(fill="x", padx=4, pady=2)

   
    # PAINEL CENTRAL — GRAFO
    

    def _painel_central(self):
        f = self.frame_centro

        # Barra de titulo
        topo = tk.Frame(f, bg="#343a40", pady=6)
        topo.pack(fill="x")
        self.label_central = tk.Label(
            topo, text="GRAFO DE COBERTURA Wi-Fi",
            font=("Arial", 12, "bold"), bg="#343a40", fg="white"
        )
        self.label_central.pack()

        # Area do grafo
        self.frame_canvas = tk.Frame(f, bg=COR_BRANCO)
        self.frame_canvas.pack(fill="both", expand=True)
        self._mostrar_mensagem_inicial()

    def _mostrar_mensagem_inicial(self):
        for w in self.frame_canvas.winfo_children():
            w.destroy()
        tk.Label(
            self.frame_canvas,
            text=(
                "V  =  ambientes  (vertices)\n"
                "E  =  cobertura de sinal  (arestas)\n"
                "      aresta (A, B) existe se um roteador\n"
                "      instalado em A alcanca o ambiente B\n\n"
                "Objetivo:  Identificar o menor numero de roteadores\n"
                "           que cobre todos os ambientes\n\n"
                "Selecione um cenario ou configure\n"
                "um ambientes para comecar."
            ),
            font=("Consolas", 11), bg=COR_BRANCO, fg="#555", justify="center"
        ).pack(expand=True)

    def _desenhar_grafo(self, conjunto=None, titulo="Grafo de Cobertura"):
        for w in self.frame_canvas.winfo_children():
            w.destroy()

        self._ultimo_conjunto = conjunto

        if self.grafo_atual is None or self.grafo_atual.total_vertices() == 0:
            tk.Label(self.frame_canvas, text="Grafo vazio.", bg=COR_BRANCO).pack(expand=True)
            return

        G = nx.Graph()
        for u, v, p in self.grafo_atual.arestas():
            G.add_edge(u, v, weight=p)
        for v in self.grafo_atual.vertices():
            if v not in G:
                G.add_node(v)

        n = G.number_of_nodes()

        # ── Layout ────────────────────────────────────────────
        # Kamada-Kawai para grafos conectados; spring para os demais
        escala = 3.8 if n <= 20 else 5.2
        espacamento = 12/ max(n ** 0.5, 1)

        try:
            pos = nx.kamada_kawai_layout(G, weight="weight", scale=escala)
        except Exception:
            pos = nx.spring_layout(
                G,
                k=espacamento,
                iterations=300,
                seed=42,
                scale=escala,
                weight=None,
            )

        if not nx.is_connected(G):
            pos = nx.spring_layout(
                G,
                k=espacamento * 1.4,
                iterations=300,
                seed=42,
                scale=escala,
                weight=None,
            )

        fig = plt.Figure(figsize=(min(12, 6 + n*0.2), min(10, 5 + n*0.15)), dpi=100) #(7, 6), dpi=100)
        fig.patch.set_facecolor(COR_BRANCO)
        ax = fig.add_subplot(111)
        ax.set_facecolor(COR_BRANCO)

        #  Cores dos nos 
        cor_no = []
        for v in G.nodes():
            if conjunto and v in conjunto:
                cor_no.append("#e63946")   # vermelho — roteador
            else:
                cor_no.append("#457b9d")   # azul — coberto

        node_size = max(420, min(1300, int(12000 / max(n, 1))))

        nx.draw_networkx_edges(
            G, pos, ax=ax,
            edge_color="#8d99ae",
            width=1.0,
            alpha=0.55,
            connectionstyle="arc3,rad=0.08",
        )

        # Nos 
        nx.draw_networkx_nodes(
            G, pos, ax=ax,
            node_color=cor_no,
            node_size=node_size,
            linewidths=1.5,
            edgecolors="#222"
        )

        # Labels fora dos nos
        centro_x = sum(x for x, _ in pos.values()) / n
        centro_y = sum(y for _, y in pos.values()) / n
        deslocamento = 0.18 if n <= 20 else 0.28
        label_pos = {}

        for vertice, (x, y) in pos.items():
            dx = x - centro_x
            dy = y - centro_y
            norma = max((dx ** 2 + dy ** 2) ** 0.5, 0.001)
            label_pos[vertice] = (
                x + deslocamento * dx / norma,
                y + deslocamento * dy / norma,
            )
        nx.draw_networkx_labels(
            G, label_pos, ax=ax,
            font_size=max(6, min(9, int(115 / max(n, 1)))),
            font_weight="bold",
            font_color="#111",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#c9c9c9", alpha=0.9),
        )

        #Arestas

        # Pesos das arestas (dist efetiva em metros) 
        if n <= 18:
            edge_labels = {(u, v): str(p) + "m"
                           for u, v, p in self.grafo_atual.arestas()}
            nx.draw_networkx_edge_labels(
                G, pos, edge_labels=edge_labels, ax=ax,
                font_size=6, font_color="#555", rotate=False,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", alpha=0.75, ec="none"),
            )

        #Legenda 
        legenda = [
            mpatches.Patch(color="#e63946", label="Roteador instalado"),
            mpatches.Patch(color="#457b9d", label="Coberto por vizinho"),
        ]
        ax.legend(handles=legenda, loc="lower right",
                  fontsize=8, framealpha=0.85)

        ax.set_title(titulo, fontsize=10, pad=8)
        ax.axis("off")
        ax.margins(0.18)
        fig.tight_layout(pad=1.2)

        canvas = FigureCanvasTkAgg(fig, master=self.frame_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.label_central.config(text=titulo)
        plt.close(fig)

    
    # PAINEL - RESULTADOS
   

    def _painel_resultados(self):
        f = self.frame_dir

        # Titulo
        tk.Label(
            f, text="RESULTADOS",
            font=("Arial", 13, "bold"),
            bg="#f8f9fa", fg=COR_ESCURO
        ).pack(pady=(4, 6))

        # Menu dos algoritmos
        btn_frame = tk.Frame(f, bg="#f8f9fa")
        btn_frame.pack(fill="x", pady=(0, 8))

        tk.Button(
            btn_frame, text="Baseline",
            command=self._executar_guloso,
            bg=COR_VERMELHO, fg="white",
            font=("Arial", 9, "bold"), relief="flat",
            cursor="hand2", padx=6, pady=4
        ).pack(side="left", expand=True, fill="x", padx=2)

        tk.Button(
            btn_frame, text="Busca Local",
            command=self._executar_heuristica,
            bg=COR_ROXO, fg="white",
            font=("Arial", 9, "bold"), relief="flat",
            cursor="hand2", padx=6, pady=4
        ).pack(side="left", expand=True, fill="x", padx=2)

        tk.Button(
            btn_frame, text="GRASP",
            command=self._executar_grasp,
            bg=COR_LARANJA, fg="white",
            font=("Arial", 9, "bold"), relief="flat",
            cursor="hand2", padx=6, pady=4
        ).pack(side="left", expand=True, fill="x", padx=2)

        # Menu comparar
        tk.Button(
            f, text="Comparar todos os algoritmos",
            command=self._comparar,
            bg=COR_VERDE, fg="white",
            font=("Arial", 9, "bold"), relief="flat",
            cursor="hand2", pady=4
        ).pack(fill="x", pady=(0, 8))

        # Area de texto
        self.texto_result = tk.Text(
            f, font=("Consolas", 9),
            wrap="word", bg="#f8f9fa", relief="flat",
            fg="#222"
        )
        self.texto_result.pack(fill="both", expand=True)
        self._log(
            "Sistema iniciado.\n\n"
            "MODELO:\n"
            "  V = ambientes\n"
            "  E = aresta (A,B) existe se\n"
            "      roteador em A alcanca B\n\n"            
        )

    
    # LOGICA DE CONTROLE    

    def _on_tipo_ambiente(self):
        tipo = self.var_tipo_ambiente.get()
        mapa = {"Predio": "predio", "Universidade": "universidade", "Hospital": "hospital"}
        if tipo in mapa:
            try:
                self.ambiente_atual = self.service.carregar_cenario(mapa[tipo])
                self._atualizar_combo_andares()
                self._log("Cenario '" + tipo + "' carregado!\n\n" + self._resumo_ambiente())
                self.grafo_atual = self.conjunto_guloso = None
                self.conjunto_heuristica = self.conjunto_grasp = None
                self._mostrar_mensagem_inicial()
            except FileNotFoundError as e:
                messagebox.showerror("Erro", str(e))
        else:
            self.ambiente_atual = self.service.criar_ambiente_vazio("Personalizado")
            self._atualizar_combo_andares()
            self._log("Ambiente personalizado criado.\nAdicione os ambientes.")
            self._mostrar_mensagem_inicial()

    def _adicionar_andar(self):
        if self.ambiente_atual is None:
            self._garantir_ambiente()
        nome = simpledialog.askstring("Novo Andar", "Nome do andar:")
        if not nome:
            return
        self.service.adicionar_andar(self.ambiente_atual, nome.strip())
        self._atualizar_combo_andares()
        self.var_andar_sel.set(nome.strip())
        self._log_append("Andar '" + nome.strip() + "' adicionado.")

    def _adicionar_area_selecionada(self):
        # Descobre o tipo interno a partir do label selecionado
        label = self.var_tipo_area.get()
        tipo  = next((k for k, v in LABEL_TIPOS.items() if v == label), label.lower())
        self._adicionar_area(tipo)

    def _adicionar_area(self, tipo):
        if self.ambiente_atual is None:
            self._garantir_ambiente()
            return
        nome_andar = self.var_andar_sel.get()
        if not nome_andar:
            messagebox.showwarning("Aviso", "Selecione ou crie um andar primeiro.")
            return
        andar = next(
            (a for a in self.ambiente_atual.andares if a.nome == nome_andar), None
        )
        if andar is None:
            messagebox.showerror("Erro", "Andar '" + nome_andar + "' nao encontrado.")
            return
        nome_area = simpledialog.askstring(
            "Novo Ambiente",
            "Nome do ambiente (" + LABEL_TIPOS.get(tipo, tipo) + "):"
        )
        if not nome_area:
            return
        n = len(andar.areas)
        x = (n % 4) * 110
        y = (n // 4) * 110
        self.service.adicionar_area(andar, nome_area.strip(), tipo, x, y, 100, 100)
        self._log(
            "Ambiente '" + nome_area.strip() + "' (" + LABEL_TIPOS.get(tipo, tipo) + ")"
            " adicionado ao " + nome_andar + ".\n\n"
            + self._resumo_ambiente()
        )

    def _garantir_ambiente(self):
        self.ambiente_atual = self.service.criar_ambiente_vazio("Personalizado")
        self.var_tipo_ambiente.set("Personalizado")
        self._atualizar_combo_andares()

    def _gerar_grafo(self):
        if not self._validar_ambiente():
            return
        try:
            alcance = float(self.var_alcance.get())
        except ValueError:
            messagebox.showerror("Erro", "Alcance deve ser um numero em metros.")
            return

        self.grafo_atual = converter_ambiente_para_grafo(self.ambiente_atual, alcance=alcance)
        self.conjunto_guloso = self.conjunto_heuristica = self.conjunto_grasp = None

        n_vert   = self.grafo_atual.total_vertices()
        n_arest  = len(self.grafo_atual.arestas())
        isolados = [v for v in self.grafo_atual.vertices()
                    if self.grafo_atual.grau(v) == 0]
        aviso = ""
        if isolados:
            aviso = ("\n\nAVISO — ambientes isolados:\n  " + str(isolados)
                     + "\n  Roteador aqui cobre apenas ele mesmo.")

        self._desenhar_grafo(titulo="Grafo de Cobertura  (alcance=" + str(alcance) + "m)")
        self._log(
            "GRAFO GERADO\n" + "-"*38 + "\n\n"
            "  Vertices : " + str(n_vert) + "\n"
            "  Arestas  : " + str(n_arest) + "\n"
            "  Alcance  : " + str(alcance) + " m"
            + aviso + "\n\n"
            "Execute um algoritmo para\n"
            "encontrar o Conjunto Dominante."
        )

    # Algoritmos

    def _executar_guloso(self):
        if not self._validar_grafo():
            return
        self.conjunto_guloso = dominante_guloso(self.grafo_atual)
        self._desenhar_grafo(self.conjunto_guloso,
                             "Baseline — roteadores em vermelho")
        self._exibir_resultado("BASELINE ", self.conjunto_guloso)

    def _executar_heuristica(self):
        if not self._validar_grafo():
            return
        if self.conjunto_guloso is None:
            self.conjunto_guloso = dominante_guloso(self.grafo_atual)
        self.conjunto_heuristica = busca_local(self.grafo_atual, self.conjunto_guloso)
        self._desenhar_grafo(self.conjunto_heuristica,
                             "Busca Local — roteadores em vermelho")
        self._exibir_resultado("HEURISTICA — BUSCA LOCAL", self.conjunto_heuristica)

    def _executar_grasp(self):
        if not self._validar_grafo():
            return
        self.conjunto_grasp = grasp(self.grafo_atual, iteracoes=20, alpha=0.3)
        self._desenhar_grafo(self.conjunto_grasp,
                             "GRASP — roteadores em vermelho")
        self._exibir_resultado("META-HEURISTICA — GRASP", self.conjunto_grasp)

    def _comparar(self):
        if not self._validar_grafo():
            return

        resultados = comparar_algoritmos(self.grafo_atual)
        n   = self.grafo_atual.total_vertices()
        alc = getattr(self.grafo_atual, "alcance", "?")

        def linha(nome, dados):
            conj = dados["solucao"]
            ef = round(n / len(conj), 1) if conj else 0
            return (
                f"{nome}\n"
                f"  Roteadores   : {len(conj)} / {n}\n"
                f"  Eficiência   : {ef} amb/roteador\n"
                f"  Locais       : {sorted(conj)}\n"
                f"  Tempo        : {dados['tempo']:.6f} s\n"
                f"  Execuções    : {dados['execucoes']}\n"
                f"  Comparações  : {dados['comparacoes']}\n"
            )

        # aqui pegamos nome e dados juntos
        melhor_nome, melhor_dados = min(resultados.items(), key=lambda kv: kv[1]["tamanho"])

        txt = (
            "COMPARAÇÃO DOS ALGORITMOS\n" + "="*38 + "\n\n"
            f"Alcance : {alc} m\n"
            f"Ambientes: {n}\n\n"
            + linha("Baseline", resultados["Baseline"]) + "\n"
            + linha("Busca Local", resultados["Busca Local"]) + "\n"
            + linha("GRASP (20 it., alpha=0.3)", resultados["GRASP"]) + "\n"
            + "-"*38 + "\n"
            f"Melhor solução : {len(melhor_dados['solucao'])} roteadores\n"
            f"  ({melhor_nome})\n"
        )

        self._log(txt)

        # Atualiza conjuntos para visualização
        self.conjunto_guloso     = resultados["Baseline"]["solucao"]
        self.conjunto_heuristica = resultados["Busca Local"]["solucao"]
        self.conjunto_grasp      = resultados["GRASP"]["solucao"]

        # desenha o grafo com a melhor solução
        self._desenhar_grafo(melhor_dados["solucao"], "Melhor solução encontrada")


    def _limpar(self):
        self.ambiente_atual      = None
        self.grafo_atual         = None
        self.conjunto_guloso     = None
        self.conjunto_heuristica = None
        self.conjunto_grasp      = None
        self.var_tipo_ambiente.set("Personalizado")
        self.combo_andares["values"] = []
        self.var_andar_sel.set("")
        self._mostrar_mensagem_inicial()
        self._log("Sistema reiniciado.")

    def _abrir_3d(self):
        if self.ambiente_atual is None or self.ambiente_atual.total_areas() == 0:
            messagebox.showwarning("Aviso", "Carregue um ambiente antes de visualizar em 3D.")
            return
        conjunto = self.conjunto_grasp or self.conjunto_heuristica or self.conjunto_guloso or set()
        alcance  = getattr(self.grafo_atual, "alcance", None)
        abrir_visualizacao_3d(self.ambiente_atual, conjunto, alcance)
        self._log_append("\nVisualizacao 3D aberta no navegador.")

   
   
    # 
    def _atualizar_combo_andares(self):
        nomes = [a.nome for a in self.ambiente_atual.andares] if self.ambiente_atual else []
        self.combo_andares["values"] = nomes
        if nomes:
            self.var_andar_sel.set(nomes[-1])

    def _resumo_ambiente(self):
        if not self.ambiente_atual:
            return ""
        linhas = [
            "Ambiente : " + self.ambiente_atual.nome,
            "Andares  : " + str(len(self.ambiente_atual.andares)),
            "Areas    : " + str(self.ambiente_atual.total_areas()), ""
        ]
        for andar in self.ambiente_atual.andares:
            linhas.append("  [" + andar.nome + "]")
            for area in andar.areas:
                linhas.append("    . " + area.nome + " (" + area.tipo + ")")
        return "\n".join(linhas)

    def _exibir_resultado(self, titulo, conjunto):
        n   = self.grafo_atual.total_vertices()
        alc = getattr(self.grafo_atual, "alcance", "?")
        det = cobertura_detalhada(conjunto, self.grafo_atual)

        so_cobertos  = sum(1 for s in det.values() if "coberto" in s)
        nao_cobertos = sum(1 for s in det.values() if "NAO" in s)
        eficiencia   = round(n / len(conjunto), 1) if conjunto else 0

        txt  = titulo + "\n" + "="*38 + "\n\n"
        txt += "Alcance            : " + str(alc) + " m\n"
        txt += "Total de ambientes : " + str(n) + "\n"
        txt += "-"*38 + "\n"
        txt += "COM roteador  [R]  : " + str(len(conjunto)) + "\n"
        txt += "Cob. vizinho  [OK] : " + str(so_cobertos) + "\n"
        if nao_cobertos:
            txt += "SEM cobertura [X]  : " + str(nao_cobertos) + "  <- PROBLEMA\n"
        txt += "-"*38 + "\n"
        txt += "Roteadores         : " + str(len(conjunto)) + " / " + str(n) + "\n"
        txt += "Eficiencia         : " + str(eficiencia) + " amb/roteador\n\n"
        txt += "DETALHE:\n" + "-"*38 + "\n"

        for v in sorted(det):
            s = det[v]
            icone = "[R] " if "roteador" in s else ("[OK]" if "coberto" in s else "[X] ")
            txt += icone + " " + v + "\n     " + s + "\n"

        self._log(txt)

    def _validar_ambiente(self):
        if self.ambiente_atual is None or self.ambiente_atual.total_areas() == 0:
            messagebox.showwarning("Aviso", "Adicione ambientes antes de gerar o grafo.")
            return False
        return True

    def _validar_grafo(self):
        if self.grafo_atual is None:
            messagebox.showwarning("Aviso", "Gere o grafo primeiro.")
            return False
        if self.grafo_atual.total_vertices() == 0:
            messagebox.showwarning("Aviso", "O grafo esta vazio.")
            return False
        return True

    def _log(self, texto):
        self.texto_result.delete("1.0", tk.END)
        self.texto_result.insert(tk.END, texto)

    def _log_append(self, texto):
        self.texto_result.insert(tk.END, texto + "\n")

    def _secao(self, parent, texto):
        tk.Frame(parent, bg="#b0b8c1", height=1).pack(fill="x", padx=4, pady=(10, 0))
        tk.Label(
            parent, text=texto,
            font=("Arial", 9, "bold"),
            bg=COR_PAINEL, fg="#333"
        ).pack(anchor="w", padx=4, pady=(2, 2))



if __name__ == "__main__":
    root = tk.Tk()
    app = JanelaPrincipal(root)
    root.mainloop()
