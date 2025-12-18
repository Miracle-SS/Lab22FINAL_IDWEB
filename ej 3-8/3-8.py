import json
import requests
from http.server import HTTPServer, BaseHTTPRequestHandler
from wsgiref.simple_server import make_server

# 3
def ejercicio3():
    print("\n--- EJERCICIO 3: httpbin GET ---")
    r = requests.get("https://httpbin.org/get").json()
    print("IP:", r["origin"])
    print("Headers:", r["headers"])
    print("Args:", r["args"])


# 4
def ejercicio4():
    print("\n--- EJERCICIO 4: PokéAPI ---")
    data = requests.get(
        "https://pokeapi.co/api/v2/pokemon?limit=10"
    ).json()
    for p in data["results"]:
        print("-", p["name"])


# 5
def ejercicio5():
    print("\nServidor básico en http://localhost:8000")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h1>HTML estatico</h1>")
            elif self.path == "/saludo":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"msg": "Hola"}).encode())
            else:
                self.send_response(404)
                self.end_headers()

    HTTPServer(("localhost", 8000), Handler).serve_forever()


# 6
def ejercicio6():
    print("\nServidor suma POST en http://localhost:8000/sumar")

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path == "/sumar":
                length = int(self.headers["Content-Length"])
                data = json.loads(self.rfile.read(length))
                resultado = data["a"] + data["b"]

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"resultado": resultado}).encode())

    HTTPServer(("localhost", 8000), Handler).serve_forever()


# 7
def ejercicio7():
    print("\nWSGI simple en http://localhost:8000")

    def app(environ, start_response):
        path = environ.get("PATH_INFO", "/")
        if path == "/":
            start_response("200 OK", [("Content-Type", "text/plain")])
            return [b"Inicio"]
        elif path == "/saludo":
            start_response("200 OK", [("Content-Type", "text/plain")])
            return [b"Hola mundo desde WSGI"]
        else:
            start_response("404 Not Found", [])
            return [b"404"]

    make_server("", 8000, app).serve_forever()


# 8
def ejercicio8():
    print("\nAPI libros en http://localhost:8000")
    libros = []
    contador = 1

    def app(environ, start_response):
        nonlocal contador
        path = environ["PATH_INFO"]
        method = environ["REQUEST_METHOD"]
        if path == "/libros" and method == "GET":
            start_response("200 OK", [("Content-Type", "application/json")])
            return [json.dumps(libros).encode()]
        if path == "/libros" and method == "POST":
            size = int(environ.get("CONTENT_LENGTH", 0))
            data = json.loads(environ["wsgi.input"].read(size))
            libro = {
                "id": contador,
                "titulo": data["titulo"],
                "autor": data["autor"],
                "anio": data["anio"]
            }
            libros.append(libro)
            contador += 1
            start_response("201 Created", [("Content-Type", "application/json")])
            return [json.dumps(libro).encode()]

        if path.startswith("/libros/") and method == "GET":
            id_buscar = int(path.split("/")[-1])
            for l in libros:
                if l["id"] == id_buscar:
                    start_response("200 OK", [("Content-Type", "application/json")])
                    return [json.dumps(l).encode()]
            start_response("404 Not Found", [])
            return [b"Libro no encontrado"]
        start_response("404 Not Found", [])
        return [b"Ruta invalida"]

    make_server("", 8000, app).serve_forever()


# Menú
while True:
    print("""
LABORATORIO 22
3. GET
4. PokéAPI
5. Servidor HTML + JSON
6. Servidor POST suma
7. WSGI simple
8. API libros
0. Salir
""")
    op = input("Seleccione opción: ")

    if op == "3":
        ejercicio3()
    elif op == "4":
        ejercicio4()
    elif op == "5":
        ejercicio5()
    elif op == "6":
        ejercicio6()
    elif op == "7":
        ejercicio7()
    elif op == "8":
        ejercicio8()
    elif op == "0":
        break
    else:
        print("Opción inválida")