import plotly.graph_objects as go

from grafico.pesos import unidades_para_metros


COR_TIPO = {
    "apartamento": "rgba(100,149,237,0.5)",
    "sala": "rgba(60,179,113,0.5)",
    "corredor": "rgba(255,215,0,0.5)",
    "area_aberta": "rgba(135,206,235,0.4)",
    "laboratorio": "rgba(218,112,214,0.5)",
    "escada": "rgba(210,180,140,0.5)",
    "elevador": "rgba(169,169,169,0.5)",
}
COR_PADRAO = "rgba(200,200,200,0.4)"
ALTURA_COMODO = 3.0
ESPACO_ANDAR = 0.5


def _vertices_cubo(x0, y0, z0, x1, y1, z1):
    vertices_x = [x0, x1, x1, x0, x0, x1, x1, x0]
    vertices_y = [y0, y0, y1, y1, y0, y0, y1, y1]
    vertices_z = [z0, z0, z0, z0, z1, z1, z1, z1]
    faces_i = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
    faces_j = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3]
    faces_k = [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]
    return vertices_x, vertices_y, vertices_z, faces_i, faces_j, faces_k


def _linhas_cubo(x0, y0, z0, x1, y1, z1):
    return [
        ([x0, x1, x1, x0, x0], [y0, y0, y0, y0, y0], [z0] * 5),
        ([x0, x1, x1, x0, x0], [y1, y1, y1, y1, y1], [z0] * 5),
        ([x0, x1, x1, x0, x0], [y0, y0, y0, y0, y0], [z1] * 5),
        ([x0, x1, x1, x0, x0], [y1, y1, y1, y1, y1], [z1] * 5),
        ([x0, x0], [y0, y1], [z0, z0]),
        ([x1, x1], [y0, y1], [z0, z0]),
        ([x0, x0], [y0, y1], [z1, z1]),
        ([x1, x1], [y0, y1], [z1, z1]),
        ([x0, x0], [y0, y0], [z0, z1]),
        ([x1, x1], [y0, y0], [z0, z1]),
        ([x0, x0], [y1, y1], [z0, z1]),
        ([x1, x1], [y1, y1], [z0, z1]),
    ]


def gerar_figura_3d(ambiente, conjunto_roteadores=None, alcance=None):
    conjunto_roteadores = conjunto_roteadores or set()
    traces = []

    for indice_andar, andar in enumerate(ambiente.andares):
        z_base = indice_andar * (ALTURA_COMODO + ESPACO_ANDAR)
        z_topo = z_base + ALTURA_COMODO

        for area in andar.areas:
            x0 = unidades_para_metros(area.x)
            y0 = unidades_para_metros(area.y)
            x1 = unidades_para_metros(area.x + area.largura)
            y1 = unidades_para_metros(area.y + area.altura)

            tem_roteador = area.nome in conjunto_roteadores
            cor = COR_TIPO.get(area.tipo.lower(), COR_PADRAO)
            borda_cor = "red" if tem_roteador else "#333"
            borda_largura = 3 if tem_roteador else 0.5

            vx, vy, vz, i, j, k = _vertices_cubo(x0, y0, z_base, x1, y1, z_topo)
            label = (
                f"{area.nome}<br>"
                f"Tipo: {area.tipo}<br>"
                f"Andar: {andar.nome}<br>"
                f"Tamanho: {(x1 - x0):.1f}m x {(y1 - y0):.1f}m"
            )

            traces.append(
                go.Mesh3d(
                    x=vx,
                    y=vy,
                    z=vz,
                    i=i,
                    j=j,
                    k=k,
                    color=cor,
                    opacity=0.65,
                    name=area.nome,
                    text=label,
                    hoverinfo="text",
                    flatshading=True,
                    lighting={"ambient": 0.8, "diffuse": 0.9},
                )
            )

            for xs, ys, zs in _linhas_cubo(x0, y0, z_base, x1, y1, z_topo):
                traces.append(
                    go.Scatter3d(
                        x=xs,
                        y=ys,
                        z=zs,
                        mode="lines",
                        line={"color": borda_cor, "width": borda_largura},
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )

            if tem_roteador:
                centro_x = (x0 + x1) / 2
                centro_y = (y0 + y1) / 2
                centro_z = z_topo + 0.3
                traces.append(
                    go.Scatter3d(
                        x=[centro_x],
                        y=[centro_y],
                        z=[centro_z],
                        mode="markers+text",
                        marker={
                            "size": 10,
                            "color": "red",
                            "symbol": "circle",
                            "line": {"color": "darkred", "width": 2},
                        },
                        text=[f"Roteador: {area.nome}"],
                        textposition="top center",
                        textfont={"size": 9, "color": "darkred"},
                        name=f"Roteador: {area.nome}",
                        hovertext=f"ROTEADOR em {area.nome}<br>Alcance: {alcance} m",
                        hoverinfo="text",
                    )
                )

    tipos_presentes = {
        area.tipo.lower()
        for andar in ambiente.andares
        for area in andar.areas
    }

    for tipo in sorted(tipos_presentes):
        traces.append(
            go.Scatter3d(
                x=[None],
                y=[None],
                z=[None],
                mode="markers",
                marker={"size": 10, "color": COR_TIPO.get(tipo, COR_PADRAO)},
                name=tipo.replace("_", " ").capitalize(),
            )
        )

    traces.append(
        go.Scatter3d(
            x=[None],
            y=[None],
            z=[None],
            mode="markers",
            marker={"size": 12, "color": "red"},
            name="Roteador",
        )
    )

    titulo = f"Visualizacao 3D - {ambiente.nome}"
    if conjunto_roteadores:
        titulo += f"<br><sub>{len(conjunto_roteadores)} roteador(es) instalado(s)"
        if alcance:
            titulo += f" | Alcance: {alcance} m"
        titulo += "</sub>"

    fig = go.Figure(data=traces)
    fig.update_layout(
        title={"text": titulo, "x": 0.5, "font": {"size": 16}},
        scene={
            "xaxis_title": "X (metros)",
            "yaxis_title": "Y (metros)",
            "zaxis_title": "Andar (Z)",
            "bgcolor": "rgb(240,242,245)",
            "xaxis": {"showbackground": True, "backgroundcolor": "rgb(230,230,250)"},
            "yaxis": {"showbackground": True, "backgroundcolor": "rgb(230,250,230)"},
            "zaxis": {"showbackground": True, "backgroundcolor": "rgb(250,230,230)"},
            "camera": {"eye": {"x": 1.8, "y": 1.8, "z": 1.2}},
            "aspectmode": "data",
        },
        margin={"l": 0, "r": 0, "t": 60, "b": 0},
        legend={"x": 0.01, "y": 0.99, "bgcolor": "rgba(255,255,255,0.8)"},
        paper_bgcolor="rgb(240,242,245)",
    )
    return fig


def abrir_visualizacao_3d(ambiente, conjunto_roteadores=None, alcance=None):
    fig = gerar_figura_3d(ambiente, conjunto_roteadores, alcance)
    fig.show()
