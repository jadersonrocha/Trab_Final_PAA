ESCALA_M = 0.05
ATENUACAO_PADRAO_M = 7

ATENUACAO_METROS = {
    ("corredor", "corredor"): 0,
    ("corredor", "area_aberta"): 0,
    ("area_aberta", "area_aberta"): 0,
    ("corredor", "sala"): 3,
    ("corredor", "apartamento"): 3,
    ("corredor", "laboratorio"): 3,
    ("corredor", "escada"): 2,
    ("escada", "escada"): 2,
    ("area_aberta", "sala"): 3,
    ("area_aberta", "laboratorio"): 3,
    ("area_aberta", "apartamento"): 3,
    ("sala", "sala"): 7,
    ("sala", "apartamento"): 7,
    ("sala", "laboratorio"): 7,
    ("apartamento", "apartamento"): 15,
    ("laboratorio", "laboratorio"): 12,
}


def calcular_atenuacao_metros(tipo1, tipo2):
    t1 = tipo1.lower()
    t2 = tipo2.lower()

    return (
        ATENUACAO_METROS.get((t1, t2))
        or ATENUACAO_METROS.get((t2, t1))
        or ATENUACAO_PADRAO_M
    )


def unidades_para_metros(unidades):
    return unidades * ESCALA_M
