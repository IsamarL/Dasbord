from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL

# Inicializamos la aplicación Flask
app = Flask(__name__)
app.secret_key = '09f78ead-8a13-11f0-9f04-089798bc6dda'  # Clave secreta para la sesión

# ----------------- CONEXIÓN A MYSQL -----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PORT'] = 8080
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'ventas'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)  # Inicializamos MySQL con la app

# ----------------- RUTAS -----------------

@app.route('/')
def inicio():
    return render_template("index.html")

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

# ----------------- LOGIN -----------------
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

        # Redirigir según rol
        if user['id_rol'] == 1:
            return render_template("admin.html", usuario=user['email'])
        else:
            return render_template("index.html", usuario=user['email'])
    else:
        flash('Usuario y Contraseña incorrecta','error')
        return render_template("login.html")

# ----------------- REGISTRO -----------------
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

        return redirect(url_for('inicio'))

    return render_template("Registro.html")


# ----------------- PÁGINA DE USUARIO -----------------
@app.route('/usuario')
def usuario():
    if 'usuario' in session:
        return render_template("usuario.html", usuario=session['usuario'])
    else:
        return redirect(url_for('login'))

# ----------------- ACERCA DE -----------------
@app.route('/acercade')
def acercade():
    return render_template("acercade.html")

# ----------------- LOGOUT -----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('inicio'))

# ----------------- MAIN -----------------
if __name__ == '__main__':
    app.run(debug=True, port=8000)
