import sqlite3
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from Models.database import get_db_connection
from werkzeug.security import check_password_hash, generate_password_hash

bp = Blueprint('auth_controller',__name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form['username']
        contraseña = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (usuario,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], contraseña):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('inicio exitoso.')
            return redirect(url_for('dashboard_controller.index'))
        else:
            flash('Credenciales incorrectas.')
        
    return render_template('auth/login.html')

@bp.route('/register', methods=['GEt', 'POST'])
def register():
    if request.method == 'POST':
        usuario = request.form['username']
        fecha = request.form['Fecha']
        contraseña = request.form['contraseña']
        confirmar = request.form['confirmar']
        
        if contraseña != confirmar:
            flash('Las contraseñas no coinciden.')
            return render_template('auth/register.html')
        
        conn = get_db_connection()
        try:
            hashed = generate_password_hash(contraseña)
            conn.execute('''
                         INSERT INTO users (username, password_hash, created_at)
                         VALUES (?,?,?)
                         ''',(usuario, hashed, fecha))
            conn.commit()
            flash('Usuario registrado correctamente')
            return redirect(url_for('auth_controller.login'))
        except sqlite3.IntegrityError:
            flash('Usuario ya registrado.')
        finally:
            conn.close()
    
    return render_template('auth/register.html')

@bp.route('/logout')
def logout():
    session.clear()
    flash('Sesion cerrada.')
    return redirect(url_for('auth_controller.login'))
    