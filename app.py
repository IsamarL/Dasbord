from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL

# =========================
# Inicialización de la app
# =========================
app = Flask(__name__)
app.secret_key = '09f78ead-8a13-11f0-9f04-089798bc6dda'  # Necesaria para sesiones y flash

# ----------------- CONEXIÓN A MYSQL -----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PORT'] = 8080         # ⚠️ Ajusta si tu MySQL corre en otro puerto
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'ventas'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

# =========================
# RUTAS PRINCIPALES
# =========================

@app.route('/')
def inicio():
    # Si el usuario está logueado y es admin → admin.html
    if 'usuario' in session:
        if session.get('rol') == 1:
            return redirect(url_for('admin'))
        return render_template("index.html", usuario=session['usuario'])
    # Si no hay sesión → página de inicio normal
    return render_template("index.html")

@app.route('/acercade')
def acercade():
    return render_template("acercade.html")

@app.route('/contacto', methods=['GET', 'POST'])
def contacto():
    user = {'nombre': '', 'email': '', 'mensaje': ''}
    if request.method == 'GET':
        user['nombre'] = request.args.get('nombre', '')
        user['email'] = request.args.get('email', '')
        user['mensaje'] = request.args.get('mensaje', '')
    return render_template("contacto.html", usuario=user)

@app.route('/contactopost', methods=['GET', 'POST'])
def contactopost():
    user = {'nombre': '', 'email': '', 'mensaje': ''}
    if request.method == 'POST':
        user['nombre'] = request.form.get('nombre', '')
        user['email'] = request.form.get('email', '')
        user['mensaje'] = request.form.get('mensaje', '')
    return render_template("contactopost.html", usuario=user)

# =========================
# LOGIN / REGISTRO / LOGOUT
# =========================

@app.route('/login', methods=['GET'])
def login():
    return render_template("login.html")

@app.route('/accesologin', methods=['POST'])
def accesologin():
    email = request.form.get('email')
    password = request.form.get('password')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM usuario WHERE email=%s AND password=%s", (email, password))
    user = cur.fetchone()
    cur.close()

    if user:
        session['usuario'] = user['email']
        session['rol'] = user['id_rol']

        flash('Inicio de sesión correcto. ¡Bienvenido!', 'success')

        # Redirigir según rol
        if user['id_rol'] == 1:
            return redirect(url_for("admin"))
        else:
            return redirect(url_for("inicio"))
    else:
        flash('Usuario y Contraseña incorrecta', 'danger')
        return render_template("login.html")

@app.route('/Registro', methods=['GET', 'POST'])
def Registro():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')
        id_rol = 2  # Rol usuario por defecto

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO usuario (email, nombre, password, id_rol) VALUES (%s, %s, %s, %s)",
                    (email, nombre, password, id_rol))
        mysql.connection.commit()
        cur.close()

        flash('Usuario registrado correctamente. Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))

    return render_template("Registro.html")

@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada con éxito.', 'info')
    return redirect(url_for('inicio'))

# =========================
# PANEL ADMIN
# =========================
@app.route('/admin')
def admin():
    if 'usuario' in session and session.get('rol') == 1:
        return render_template('admin.html')
    else:
        flash('Debes iniciar sesión como administrador para acceder al panel', 'warning')
        return redirect(url_for('login'))

# =========================
# OTRAS RUTAS (placeholder)
# =========================
@app.route('/usuario')
def usuario():
    if 'usuario' in session:
        return render_template("usuario.html", usuario=session['usuario'])
    else:
        flash('Debes iniciar sesión para acceder a tu perfil', 'warning')
        return redirect(url_for('login'))

@app.route('/listar')
def listar():
    return "Vista de perfil (en construcción)"

@app.route('/listar_productos_agregados')
def listar_productos_agregados():
    return "Vista para registrar productos (en construcción)"

@app.route('/listar_productos')
def listar_productos():
    return "Vista para listar productos (en construcción)"

# =========================
# MAIN
# =========================
if __name__ == '__main__':
    app.run(debug=True, port=8000)
