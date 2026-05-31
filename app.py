# Conversor de temperatura

# Importar módulos o librerias
from flask import Flask, render_template, request, redirect, url_for
from datetime import date # Para la fecha
import sqlite3 # Para la base de datos

# Inicializar la aplicación
app = Flask(__name__)

def init_db():
    # Realizamos la conexión a la base de datos con conn
    conn = sqlite3.connect("historial.db")
    cursor = conn.cursor() # cursor ejecuta los comandos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversiones (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   fecha DATE,
                   temperatura TEXT,
                   escala_origen TEXT,
                   escala_destino TEXT,
                   resultado REAL)
    """)
    conn.commit()
    conn.close()

init_db()

# Ruta principal
@app.route("/", methods=['GET', 'POST'])
def inicio():
    # Creamos variables vacías para empezar en cero
    celsius = None
    temperatura = None
    fahrenheit = None
    kelvin = None
    rankine = None
    error = None
    escala_origen = None
    escala_destino = None
    resultado = None

    # Si el usuario presiona el botón (hizo un POST)
    if request.method == "POST":

        try:
            temperatura = float(request.form["temperatura"])
            escala_origen = request.form["escala_origen"]
            escala_destino = request.form["escala_destino"]

            if escala_origen == escala_destino:
                error = "Elige escalas diferentes"
            else:
                if escala_origen == "celsius":
                    if escala_destino == "fahrenheit":
                        fahrenheit = round((temperatura * 9/5) + 32, 2)
                        resultado = fahrenheit
                    elif escala_destino == "kelvin":
                        kelvin = round(temperatura + 273.15, 2)
                        resultado = kelvin
                    elif escala_destino == "rankine":
                        rankine = round((temperatura + 273.15) * 9/5, 2)
                        resultado = rankine

                elif escala_origen == "fahrenheit":
                    if escala_destino == "celsius":
                        celsius = round((temperatura - 32) * 5/9, 2)
                        resultado = celsius
                    elif escala_destino == "kelvin":
                        kelvin = round((temperatura - 32) * 5/9 + 273.15, 2)
                        resultado = kelvin
                    elif escala_destino == "rankine":
                        rankine = round(temperatura + 459.67, 2)
                        resultado = rankine

                elif escala_origen == "kelvin":
                    if escala_destino == "celsius":
                        celsius = round(temperatura - 273.15, 2)
                        resultado = celsius
                    elif escala_destino == "fahrenheit":
                        fahrenheit = round((temperatura - 273.15) * 9/5 + 32, 2)
                        resultado = fahrenheit
                    elif escala_destino == "rankine":
                        rankine = round(temperatura * 9/5, 2)
                        resultado = rankine

                elif escala_origen == "rankine":
                    if escala_destino == "celsius":
                        celsius = round((temperatura - 491.67) * 5/9, 2)
                        resultado = celsius
                    elif escala_destino == "fahrenheit":
                        fahrenheit = round(temperatura - 459.67, 2)
                        resultado = fahrenheit
                    elif escala_destino == "kelvin":
                        kelvin = round(temperatura * 5/9, 2)
                        resultado = kelvin

                # Guardar en la base de datos
                conn = sqlite3.connect("historial.db")
                cursor = conn.cursor()
                fecha = date.today()
                cursor.execute(
                    "INSERT INTO conversiones (fecha, temperatura, escala_origen, escala_destino, resultado) VALUES (?, ?, ?, ?, ?)",
                    (fecha, temperatura, escala_origen, escala_destino, resultado)
                )
                conn.commit()
                conn.close()

        except ValueError:
            error = "La temperatura debe ser un número"

    # Enviamos los datos al HTML
    return render_template('conversor.html',
        temperatura=temperatura,
        celsius=celsius,
        fahrenheit=fahrenheit,
        kelvin=kelvin,
        rankine=rankine,
        error=error,
        escala_origen=escala_origen,
        escala_destino=escala_destino,
        resultado=resultado
    )


# Ruta del historial
@app.route("/historial")
def historial():
    conn = sqlite3.connect("historial.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM conversiones")
    conversiones = cursor.fetchall()
    conn.close()
    return render_template('historial.html', conversiones=conversiones)

# Ruta de borrar historial
@app.route("/borrar", methods=["POST"])
def borrar():
    conn = sqlite3.connect("historial.db")
    cursor = conn.cursor()
    
    # Elimina todos los registros de la tabla
    cursor.execute("DELETE FROM conversiones")
    
    # Guarda los cambios en la base de datos
    conn.commit()
    conn.close() 
    
    # Redirige al historial
    return redirect(url_for('historial'))

# Ejecutar la aplicación
if __name__ == '__main__':
    app.run(debug=True)