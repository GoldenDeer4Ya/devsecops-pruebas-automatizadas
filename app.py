from flask import Flask, request

app = Flask(__name__)
# INSEGURO (intencional para la actividad): clave secreta escrita en el código
app.secret_key = "clave-super-secreta-123"


@app.route("/")
def index():
    return '<h1>App vulnerable</h1><a href="/hello?name=TEST">Saludar</a>'


@app.route("/hello")
def hello():
    name = request.args.get("name", "Mundo")
    # INSEGURO (intencional): la entrada se devuelve sin escapar -> XSS reflejado
    return f"<h1>Hola {name}!</h1>"


if __name__ == "__main__":
    # INSEGURO (intencional): modo debug expuesto en todas las interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)
