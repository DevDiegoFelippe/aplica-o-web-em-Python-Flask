import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = 'notas.db'

# --- 1. FUNÇÕES DO BANCO DE DADOS ---
def get_db_connection():
    """Conecta ao banco de dados SQLite."""
    conn = sqlite3.connect(DATABASE)
    # Configura a conexão para retornar linhas como dicionários (útil para o Flask)
    conn.row_factory = sqlite3.Row 
    return conn

# ... (código existente) ...

def get_nota(nota_id):
    """Busca uma nota pelo ID. Retorna None se não encontrar."""
    conn = get_db_connection()
    nota = conn.execute('SELECT * FROM notas WHERE id = ?', (nota_id,)).fetchone()
    conn.close()
    
    # Se a nota não for encontrada, retorna uma página de erro 404
    if nota is None:
        from flask import abort # Importa abort apenas se necessário
        abort(404)
        
    return nota

# ... (código existente) ...

def init_db():
    """Inicializa o banco de dados e cria a tabela Notas."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Criando a tabela Notas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            conteudo TEXT NOT NULL,
            data_criacao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Inicializa o banco de dados ao iniciar a aplicação (ou primeira vez)
init_db()


# --- 2. ROTAS DA APLICAÇÃO FLASK ---

@app.route('/')
def index():
    """Rota da página inicial: Lista todas as notas."""
    conn = get_db_connection()
    
    # Executa o SELECT para recuperar todas as notas
    notas = conn.execute('SELECT * FROM notas ORDER BY data_criacao DESC').fetchall()
    
    conn.close()
    
    # Renderiza o template index.html, passando a lista de notas
    return render_template('index.html', notas=notas)

@app.route('/adicionar', methods=('GET', 'POST'))
def adicionar():
    """Rota para adicionar uma nova nota."""
    
    if request.method == 'POST':
        # Recupera dados do formulário
        titulo = request.form['titulo']
        conteudo = request.form['conteudo']
        
        if titulo and conteudo:
            #Insere no banco de dados
            conn = get_db_connection()
            conn.execute('INSERT INTO notas (titulo, conteudo) VALUES (?, ?)',
                         (titulo, conteudo))
            conn.commit()
            conn.close()

            
            
            #Redireciona de volta para a página inicial APÓS salvar
            return redirect(url_for('index'))

    
    return render_template('adicionar.html')



@app.route('/<int:id>/excluir', methods=('POST',))
def excluir(id):
    """Rota para excluir uma nota pelo ID."""
    conn = get_db_connection()
    # DELETE com WHERE é crucial!
    conn.execute('DELETE FROM notas WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

# --- 3. EXECUTAR APLICAÇÃO ---
if __name__ == '__main__':
    # Roda a aplicação no modo debug, o que é útil para desenvolvimento
    app.run(debug=True)