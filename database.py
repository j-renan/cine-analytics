import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def obter_conexao():
    try:
        if os.environ.get("DB_HOST") == "localhost":
            conn = psycopg2.connect(
                host=os.environ.get("DB_HOST"),
                database=os.environ.get("DB_NAME"),
                user=os.environ.get("DB_USER"),
                password=os.environ.get("DB_PASSWORD"),
                sslmode="disable",
                channel_binding="disable",
                cursor_factory=RealDictCursor
            )
        else:
            conn = psycopg2.connect(
                host=os.environ.get("DB_HOST"),
                database=os.environ.get("DB_NAME"),
                user=os.environ.get("DB_USER"),
                password=os.environ.get("DB_PASSWORD"),
                sslmode=os.environ.get("DB_SSLMODE"),
                channel_binding=os.environ.get("DB_CHANNEL_BINDING"),
                cursor_factory=RealDictCursor
            )
        return conn
    except Exception as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

def inicializar_banco():
    """Cria as tabelas se elas não existirem."""
    conn = obter_conexao()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS filmes (
                        id SERIAL PRIMARY KEY,
                        tmdb_id INTEGER UNIQUE NOT NULL,
                        titulo VARCHAR(255) NOT NULL,
                        caminho_poster VARCHAR(255),
                        duracao INTEGER,
                        generos TEXT,
                        nota_media FLOAT,
                        sinopse TEXT,
                        data_lancamento VARCHAR(20),
                        adicionado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    CREATE INDEX IF NOT EXISTS idx_filmes_titulo ON filmes(titulo);
                """)
                conn.commit()
                print("Banco de dados inicializado com sucesso.")
        except Exception as e:
            print(f"Erro ao inicializar banco de dados: {e}")
        finally:
            conn.close()
