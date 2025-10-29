from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from Models.database import get_db_connection
from datetime import datetime

bp = Blueprint('post', __name__)

# Ruta principal: muestra todos los posts
@bp.route('/')
def index():
    conn = get_db_connection()
    posts = conn.execute('''
        SELECT posts.id, posts.title, posts.content, posts.created_at, users.username
        FROM posts
        JOIN users ON posts.user_id = users.id
        ORDER BY posts.created_at DESC
    ''').fetchall()
    conn.close()
    return render_template('dashboard/index.html', posts=posts)

# Dashboard: solo para usuarios logueados
@bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Debes iniciar sesión para acceder al dashboard.', 'warning')
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    posts = conn.execute('SELECT * FROM posts WHERE user_id = ? ORDER BY created_at DESC',
                         (session['user_id'],)).fetchall()
    conn.close()
    return render_template('users/dashboard.html', posts=posts)

# Crear nuevo post
@bp.route('/create', methods=['GET', 'POST'])
def create_post():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        created_at = datetime.utcnow().isoformat()

        conn = get_db_connection()
        conn.execute('INSERT INTO posts (title, content, user_id, created_at) VALUES (?, ?, ?, ?)',
                     (title, content, session['user_id'], created_at))
        conn.commit()
        conn.close()
        flash('Post creado exitosamente.', 'success')
        return redirect(url_for('post.dashboard'))

    return render_template('post/post.html', action='Crear')

# Editar post
@bp.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    post = conn.execute('SELECT * FROM posts WHERE id = ? AND user_id = ?', (post_id, session['user_id'])).fetchone()

    if not post:
        conn.close()
        flash('Post no encontrado o no autorizado.', 'danger')
        return redirect(url_for('post.dashboard'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        conn.execute('UPDATE posts SET title = ?, content = ? WHERE id = ?',
                     (title, content, post_id))
        conn.commit()
        conn.close()
        flash('Post actualizado.', 'info')
        return redirect(url_for('post.dashboard'))

    conn.close()
    return render_template('post/post.html', post=post, action='Editar')

# Eliminar post
@bp.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM posts WHERE id = ? AND user_id = ?', (post_id, session['user_id']))
    conn.commit()
    conn.close()
    flash('Post eliminado.', 'warning')
    return redirect(url_for('post.dashboard'))
