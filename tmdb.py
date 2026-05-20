import requests
import os
from dotenv import load_dotenv

load_dotenv()

CHAVE_API_TMDB = os.getenv("TMDB_API_KEY")
URL_BASE = "https://api.themoviedb.org/3"
URL_IMAGEM_BASE = "https://image.tmdb.org/t/p/w500"

def _requisicao_get(endpoint, parametros=None):
    if not CHAVE_API_TMDB or CHAVE_API_TMDB == "YOUR_TMDB_API_KEY_HERE":
        print("AVISO: CHAVE_API_TMDB não configurada.")
        return None
        
    parametros = parametros or {}
    parametros.update({'api_key': CHAVE_API_TMDB, 'language': 'pt-BR'})
    
    try:
        resposta = requests.get(f"{URL_BASE}{endpoint}", params=parametros)
        resposta.raise_for_status()
        return resposta.json()
    except Exception as e:
        print(f"Erro na API TMDB: {e}")
        return None

def buscar_filmes(consulta):
    if not consulta: return []
    dados = _requisicao_get("/search/movie", {"query": consulta})
    return dados.get('results', []) if dados else []

def obter_detalhes_filme(id_filme):
    return _requisicao_get(f"/movie/{id_filme}")

def obter_url_poster(caminho):
    return f"{URL_IMAGEM_BASE}{caminho}" if caminho else None
