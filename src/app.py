from flask import Flask, render_template, request, redirect, url_for, session
from dotenv import load_dotenv
import mysql.connector
from os import getenv
from werkzeug.security import check_password_hash, generate_password_hash
import requests


load_dotenv()


app = Flask(__name__)

app.secret_key=getenv("SECRET_KEY")


def get_conn():

    try:
        return mysql.connector.connect(
            host="localhost",
            user=getenv("DB_USER"),
            passwd=getenv("DB_PASSWORD"),
            database="examen_dwes_2",
        )
    except Exception as e:
        print(e)


@app.route("/")
def home():
    
    get_favoritos()
    return render_template("home.html")


@app.route("/about")
def about():

    return render_template("about.html")


@app.route("/register")
def register():

    return render_template("register.html")

@app.route("/register", methods=["POST"])
def register_submit():

    conn = get_conn()
    try:
        cursor = conn.cursor(dictionary=True)
        email = request.form.get("email_register")
        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query,(email,))
        user = cursor.fetchone()
        if user:
            print("el usuario ya existe")
            return redirect(url_for("register"))
        password = request.form.get("password_register")
        if not password or not email:
            print("Se tienen que llenar todos los campos")
            return redirect(url_for("register"))
        password_hash = generate_password_hash(password)
        query1 = "INSERT INTO users(email, password_hash) VALUES (%s, %s)"
        cursor.execute(query1,(email, password_hash))
        conn.commit()
        query3 ="SELECT * FROM users WHERE email = %s"
        cursor.execute(query3,(email,))
        user_completo = cursor.fetchone()
        session["user_id"] = user_completo["id"]
        url = "https://futuramaapi.com/api/random/character"
        for i in range(5):
            data = requests.get(url)
            response = data.json()
            query2 = "INSERT INTO favoritos(image, info) VALUES (%s, %s)"
            cursor.execute(query2, (response["image"], response["name"]))
            conn.commit()
            print("he llegado")
        return redirect(url_for("dashboard"))
        
    except Exception as e:
        print(e)
        return redirect(url_for("register"))
    finally:
        conn.close()


@app.route("/login")
def login():

    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login_submit():

    conn = get_conn()
    try:

        cursor = conn.cursor(dictionary=True)
        email = request.form.get("email")
        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query,(email,))
        user = cursor.fetchone()
        password = request.form.get("password")
        if not email or not password:
            print("Se deben rellenar todos los campos")
            return redirect(url_for("login"))
        if email == user["email"] and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        else:
            return redirect(url_for("login"))
        
    except Exception as e:
        print(e)
        return redirect(url_for("login"))
    finally:
        conn.close() 
    

@app.route("/dashboard")
def dashboard(data):

    if "user_id" not in session:
        return redirect(url_for("login"))
    if "user_id" in session:
        return render_template("dashboard.html")
   
    conn = get_conn()
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM favoritos"
        cursor.execute(query)
        resultado = cursor.fetchall()
        print(resultado)
        data = resultado
    except Exception as e:
        print(e)


@app.route("/logout")
def logout():
    session.clear()
    print("se cerró la sesión.")
    return redirect(url_for("login"))


def pagina_no_encontrada(error):

    return render_template("404.html")


if __name__ == "__main__":

    app.register_error_handler(404, pagina_no_encontrada)
    app.run(debug=True)