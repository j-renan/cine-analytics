import os
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from dotenv import load_dotenv
from collections import Counter
from psycopg2.extras import RealDictCursor

# Importações Funcionais
from database import obter_conexao, inicializar_banco
import tmdb
import relatorios

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_key_cine_analytics')

# Inicializar Banco
inicializar_banco()

def obter_estatisticas(filmes):
    if not filmes:
        return {'tempo_total': 0, 'nota_media': 0, 'genero_favorito': 'Nenhum', 'quantidade': 0}
    
    tempos = []
    for f in filmes:
        if f['duracao']:
            tempos.append(f['duracao'])
            
    notas = []
    for f in filmes:
        if f['nota_media']:
            notas.append(f['nota_media'])
    
    generos = []
    for f in filmes:
        if f['generos']:
            generos.extend(f['generos'].split(','))
    
    nota_media_final = 0
    if notas:
        nota_media_final = round(sum(notas) / len(notas), 1)
        
    genero_favorito = 'Nenhum'
    if generos:
        genero_favorito = Counter(generos).most_common(1)[0][0]
    
    return {
        'tempo_total': sum(tempos),
        'nota_media': nota_media_final,
        'genero_favorito': genero_favorito,
        'quantidade': len(filmes)
    }

@app.route('/')
def index():
    conn = obter_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM filmes ORDER BY adicionado_em DESC")
    watchlist = cur.fetchall()
    
    cur.close()
    conn.close()
    
    estatisticas = obter_estatisticas(watchlist)
    
    return render_template('index.html', watchlist=watchlist, estatisticas=estatisticas)

@app.route('/pesquisar')
def pesquisar():
    consulta = request.args.get('consulta', '')
    resultados = tmdb.buscar_filmes(consulta) if consulta else []
    return render_template('search.html', resultados=resultados, consulta=consulta)

@app.route('/watchlist/adicionar', methods=['POST'])
def adicionar():
    tmdb_id = request.form.get('tmdb_id')
    
    conn = obter_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT id FROM filmes WHERE tmdb_id = %s", (tmdb_id,))
    filme_local = cur.fetchone()
    
    if filme_local:
        cur.close()
        conn.close()
        flash('Este filme já está na sua lista!', 'warning')
        return redirect(url_for('index'))
    
    detalhes = tmdb.obter_detalhes_filme(tmdb_id)
    if detalhes:
        dados_filme = {
            'tmdb_id': tmdb_id,
            'titulo': detalhes.get('title'),
            'caminho_poster': detalhes.get('poster_path'),
            'duracao': detalhes.get('runtime'),
            'generos': ",".join([g['name'] for g in detalhes.get('genres', [])]),
            'nota_media': detalhes.get('vote_average'),
            'sinopse': detalhes.get('overview'),
            'data_lancamento': detalhes.get('release_date')
        }
        
        cur.execute("""
            INSERT INTO filmes (tmdb_id, titulo, caminho_poster, duracao, generos, nota_media, sinopse, data_lancamento)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            dados_filme['tmdb_id'], dados_filme['titulo'], dados_filme['caminho_poster'],
            dados_filme['duracao'], dados_filme['generos'], dados_filme['nota_media'],
            dados_filme['sinopse'], dados_filme['data_lancamento']
        ))
        conn.commit()
        cur.close()
        conn.close()
        flash(f'"{dados_filme["titulo"]}" adicionado com sucesso!', 'success')
    else:
        cur.close()
        conn.close()
        flash('Erro ao buscar detalhes do filme.', 'danger')
        
    return redirect(url_for('index'))

@app.route('/watchlist/remover/<int:id>')
def remover(id):
    conn = obter_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("DELETE FROM filmes WHERE id = %s", (id,))
    conn.commit()
    
    cur.close()
    conn.close()
    flash('Filme removido!', 'info')
    return redirect(url_for('index'))

@app.route('/exportar/excel')
def excel():
    conn = obter_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM filmes ORDER BY adicionado_em DESC")
    filmes = cur.fetchall()
    
    cur.close()
    conn.close()
            
    return send_file(relatorios.gerar_excel(filmes), 
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     as_attachment=True, download_name='minha_lista.xlsx')

@app.route('/exportar/pdf')
def pdf():
    conn = obter_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM filmes ORDER BY adicionado_em DESC")
    filmes = cur.fetchall()
    
    estatisticas = obter_estatisticas(filmes)
    
    cur.close()
    conn.close()
            
    return send_file(relatorios.gerar_pdf(filmes, estatisticas),
                     mimetype='application/pdf', as_attachment=True, download_name='relatorio_cine.pdf')

if __name__ == '__main__':
    app.run(debug=True)
