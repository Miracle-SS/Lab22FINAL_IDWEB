from wsgiref.simple_server import make_server
import json
import os



equipos = [
    {"id": 1, "nombre": "Real Madrid", "ciudad": "Madrid", "nivelAtaque": 10, "nivelDefensa": 9},
    {"id": 2, "nombre": "Barcelona", "ciudad": "Barcelona", "nivelAtaque": 9, "nivelDefensa": 8},
    {"id": 3, "nombre": "Melgar", "ciudad": "Arequipa", "nivelAtaque": 5, "nivelDefensa": 4},
]
next_id = 4

def response(start_response, body, status="200 OK", content_type="text/plain"):
    headers = [("Content-Type", content_type)]
    start_response(status, headers)
    return [body.encode("utf-8")]
def not_found(start_response):
    return response(start_response, "404 - Recurso no encontrado", "404 Not Found")

def serve_static(path, start_response):
    file_path = "static" + path.replace("/static", "")
    if not os.path.exists(file_path):
        return not_found(start_response)

    ext = file_path.split(".")[-1]
    content_types = {
        "html": "text/html",
        "css": "text/css",
        "js": "application/javascript"
    }
    content_type = content_types.get(ext, "text/plain")

    with open(file_path, "r", encoding="utf-8") as f:
        return response(start_response, f.read(), content_type=content_type)

def app(environ, start_response):
    global next_id
    path = environ["PATH_INFO"]
    method = environ["REQUEST_METHOD"]

    if path == "/" or path.startswith("/static"):
        if path == "/":
            path = "/static/index.html"
        return serve_static(path, start_response)
    if path == "/equipos" and method == "GET":
        return response(
            start_response,
            json.dumps(equipos, indent=4, ensure_ascii=False),
            content_type="application/json"
        )
    if path == "/equipos" and method == "POST":
        try:
            size = int(environ.get("CONTENT_LENGTH", 0))
            body = environ["wsgi.input"].read(size).decode("utf-8")
            data = json.loads(body)

            nuevo = {
                "id": next_id,
                "nombre": data["nombre"],
                "ciudad": data["ciudad"],
                "nivelAtaque": data["nivelAtaque"],
                "nivelDefensa": data["nivelDefensa"]
            }
            equipos.append(nuevo)
            next_id += 1

            return response(
                start_response,
                json.dumps(nuevo, ensure_ascii=False),
                "201 Created",
                "application/json"
            )
        except:
            return response(start_response, "Error en datos", "400 Bad Request")
    if path.startswith("/equipos/") and method == "GET":
        try:
            equipo_id = int(path.split("/")[-1])
            for e in equipos:
                if e["id"] == equipo_id:
                    return response(
                        start_response,
                        json.dumps(e, ensure_ascii=False),
                        content_type="application/json"
                    )
            return not_found(start_response)
        except:
            return not_found(start_response)

    return not_found(start_response)

# Servidor
if __name__ == "__main__":
    print("Servidor WSGI corriendo en http://localhost:8000")
    server = make_server("", 8000, app)
    server.serve_forever()