import json
from pathlib import Path

from models.ambiente import Ambiente
from models.andar import Andar
from models.area import Area


CENARIOS_DIR = Path(__file__).resolve().parents[1] / "ambiente" / "cenarios"


class AmbienteService:
    def listar_cenarios(self):
        if not CENARIOS_DIR.is_dir():
            return []

        return sorted(arquivo.stem for arquivo in CENARIOS_DIR.glob("*.json"))

    def carregar_cenario(self, nome):
        caminho = CENARIOS_DIR / f"{nome}.json"
        if not caminho.is_file():
            raise FileNotFoundError(f"Cenario '{nome}' nao encontrado em {CENARIOS_DIR}")

        with caminho.open(encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        return self._montar_ambiente(nome, dados)

    def _montar_ambiente(self, nome, dados):
        ambiente = Ambiente(nome)

        for dados_andar in dados.get("andares", []):
            andar = Andar(dados_andar.get("nome", "Andar"))

            for dados_area in dados_andar.get("areas", []):
                area = Area(
                    nome=dados_area.get("nome", "Area"),
                    tipo=dados_area.get("tipo", "sala"),
                    x=dados_area.get("x", 0),
                    y=dados_area.get("y", 0),
                    largura=dados_area.get("largura", 100),
                    altura=dados_area.get("altura", 100),
                )
                andar.adicionar_area(area)

            ambiente.adicionar_andar(andar)

        return ambiente

    def criar_ambiente_vazio(self, nome):
        return Ambiente(nome)

    def adicionar_andar(self, ambiente, nome_andar):
        andar = Andar(nome_andar)
        ambiente.adicionar_andar(andar)
        return andar

    def adicionar_area(self, andar, nome, tipo, x=0, y=0, largura=100, altura=100):
        area = Area(nome, tipo, x, y, largura, altura)
        andar.adicionar_area(area)
        return area

    def salvar_cenario(self, ambiente, nome_arquivo=None):
        nome = nome_arquivo or ambiente.nome
        caminho = CENARIOS_DIR / f"{nome}.json"

        dados = {"andares": []}
        for andar in ambiente.andares:
            dados_andar = {"nome": andar.nome, "areas": []}
            for area in andar.areas:
                dados_andar["areas"].append(
                    {
                        "nome": area.nome,
                        "tipo": area.tipo,
                        "x": area.x,
                        "y": area.y,
                        "largura": area.largura,
                        "altura": area.altura,
                    }
                )
            dados["andares"].append(dados_andar)

        CENARIOS_DIR.mkdir(parents=True, exist_ok=True)
        with caminho.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=2, ensure_ascii=False)

        return str(caminho)
