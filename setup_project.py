import os

def crear_estructura_proyecto():
    # 1. Definición de directorios requeridos
    directorios = [
        "simulation",
        "core",
        "utils"
    ]
    
    for carpeta in directorios:
        os.makedirs(carpeta, exist_ok=True)
        print(f"📁 Directorio creado o verificado: /{carpeta}")
        
    # 2. Código de la web de simulación (Fase 1)
    codigo_web = """from flask import Flask, render_template_string
import random

app = Flask(__name__)

HTML_TEMPLATE = \"\"\"
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Sistema de Escaneado Logístico - Simulación</title>
    <style>
        body { font-family: 'Arial', sans-serif; background-color: #1a202c; color: white; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .panel { background-color: #2d3748; padding: 30px; border-radius: 12px; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5); width: 400px; text-align: center; border: 2px solid #4a5568; }
        h1 { color: #63b3ed; font-size: 20px; margin-bottom: 20px; text-transform: uppercase; letter-spacing: 1px; }
        .campo { margin-bottom: 15px; text-align: left; }
        label { color: #a0aec0; font-size: 12px; font-weight: bold; display: block; margin-bottom: 5px; }
        .valor { background-color: #1a202c; padding: 10px; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 16px; color: #48bb78; border: 1px solid #4a5568; }
        .info-box { border: 2px dashed #e53e3e; padding: 10px; border-radius: 8px; margin-top: 20px; background-color: rgba(229, 62, 62, 0.1); }
        .info-box label { color: #fc8181; }
    </style>
    <script>setTimeout(function(){ location.reload(); }, 4000);</script>
</head>
<body>
    <div class="panel">
        <h1>Registro de Entrada</h1>
        <div class="campo"><label>OPERARIO ID</label><div class="valor">OP-9482</div></div>
        <div class="campo"><label>ESTACIÓN</label><div class="valor">HUB-MADRID-04</div></div>
        <div class="info-box">
            <label>▼ RECUADRO DE INFORMACIÓN DEL PAQUETE ▼</label>
            <div class="campo" style="margin-top: 10px;">
                <label>CÓDIGO DE BARRAS / ID</label>
                <div class="valor">{{ package_id }}</div>
            </div>
            <div class="campo">
                <label>PESO REGISTRADO</label>
                <div class="valor">{{ peso }} kg</div>
            </div>
        </div>
    </div>
</body>
</html>
\"\"\"

@app.route('/')
def index():
    package_id = f"PKG{random.randint(10000000, 99999999)}"
    peso = round(random.uniform(0.5, 32.0), 2)
    return render_template_string(HTML_TEMPLATE, package_id=package_id, peso=peso)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
"""
    
    # 3. Escribir el script de simulación en su ubicación correcta
    with open(os.path.join("simulation", "web_simulada.py"), "w", encoding="utf-8") as f:
        f.write(codigo_web)
    print("📄 Archivo /simulation/web_simulada.py generado correctamente.")

    # 4. Crear archivos base vacíos para estructurar el core
    archivos_core = ["__init__.py", "capturer.py", "processor.py", "tracker.py"]
    for archivo in archivos_core:
        path_archivo = os.path.join("core", archivo)
        if not os.path.exists(path_archivo):
            with open(path_archivo, "w", encoding="utf-8") as f:
                f.write("# Módulo de arquitectura del core de telemetría\n")
            print(f"📄 Archivo base creado: /{path_archivo}")

    print("\n✅ Estructura inicial del entorno completada con éxito.")

if __name__ == "__main__":
    crear_estructura_proyecto()