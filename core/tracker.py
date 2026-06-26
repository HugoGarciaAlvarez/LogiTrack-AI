# core/tracker.py
import os
import torch

# =====================================================================
# SOLUCIÓN DE INGENIERÍA: PARCHEO DINÁMICO PARA PYTORCH 2.6+
# =====================================================================
_original_torch_load = torch.load
def safe_torch_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)
torch.load = safe_torch_load
# =====================================================================

import time
import json
import cv2
import numpy as np
from datetime import datetime
from ultralytics import YOLO

from core.capturer import ScreenCapturer
from core.processor import ImageProcessor

class TelemetryTracker:
    def __init__(self, json_path="registro_paquetes.json"):
        self.capturer = ScreenCapturer()
        self.processor = ImageProcessor()
        self.json_path = json_path
        self.ultimo_registro = None
        
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, "runs", "detect", "train", "weights", "best.pt")
        
        if os.path.exists(model_path):
            print(f"🧠 [OK] Cargando tu IA entrenada desde: {model_path}")
            self.model = YOLO(model_path)
        else:
            print("⚠️ [AVISO] Usando modelo base por defecto.")
            self.model = YOLO("yolov8n.pt")

    def _persistir_datos(self, id_paquete, peso, operario, estacion):
        # Limpieza rápida de formatos antes de guardar en el JSON
        peso_limpio = peso.lower().replace(" ", "").replace("kg", "") + " kg" if peso and peso != "No detectado" else "No detectado"
        
        registro = {
            "timestamp": datetime.now().isoformat(timespec='milliseconds'),
            "id_paquete": id_paquete.strip(),
            "peso": peso_limpio.strip(),
            "operario_id": operario.strip() if operario else "No detectado",
            "estacion": estacion.strip() if estacion else "No detectado"
        }
        
        if os.path.exists(self.json_path):
            with open(self.json_path, "r", encoding="utf-8") as f:
                try: 
                    historico = json.load(f)
                except json.JSONDecodeError: 
                    historico = []
        else:
            historico = []
            
        historico.append(registro)
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(historico, f, indent=4, ensure_ascii=False)
        print(f"💾 [JSON DINÁMICO] 📦 {id_paquete} | ⚖️ {peso_limpio} | 🧑‍💻 {operario} | 🏢 {estacion}")

    def evaluar_lectura(self, lineas_texto):
        if not lineas_texto or len(lineas_texto) < 2: return
        
        id_paquete = None
        peso_paquete = "No detectado"
        operario_detectado = "No detectado"
        estacion_detectada = "No detectado"
        
        # Mapeo posicional dinámico según el orden detectado en el formulario
        for idx, linea in enumerate(lineas_texto):
            linea_limpia = linea.strip().upper()
            
            # 1. Cazar Operario ID
            if "OPERAR" in linea_limpia or "OPERARIO" in linea_limpia:
                if idx + 1 < len(lineas_texto):
                    operario_detectado = lineas_texto[idx + 1].strip().upper().replace(" ", "")
            
            # 2. Cazar Estación
            if "ESTAC" in linea_limpia or "ESTACK" in linea_limpia:
                if idx + 1 < len(lineas_texto):
                    estacion_detectada = lineas_texto[idx + 1].strip().upper().replace(" ", "")
            
            # 3. Cazar Código de Barras / ID
            if "CÓDIGO" in linea_limpia or "BARRAS" in linea_limpia or "ID" in linea_limpia:
                if idx + 1 < len(lineas_texto):
                    crudo_id = lineas_texto[idx + 1].strip().upper().replace(" ", "")
                    # Corrección de la firma inicial del ID por ruido del OCR si hace falta
                    if any(crudo_id.startswith(x) for x in ["P3G", "PZG", "PG"]):
                        id_paquete = "PKG" + crudo_id[3:] if crudo_id.startswith("PG") else "PKG" + crudo_id[3:]
                    else:
                        id_paquete = crudo_id
            
            # 4. Cazar Peso Registrado
            if "PESO" in linea_limpia or "REGISTRADO" in linea_limpia:
                if idx + 1 < len(lineas_texto):
                    peso_paquete = lineas_texto[idx + 1].strip().upper()

        # Respaldo de seguridad si el método posicional falla para el ID del paquete
        if not id_paquete:
            for linea in lineas_texto:
                if any(x in linea.upper() for x in ["PKG", "PG1", "PG2", "P3G", "PZG"]):
                    id_paquete = linea.strip().upper().replace(" ", "")
                    break

        # Si tenemos un ID válido y hay un cambio de estado, escribimos en el JSON
        if id_paquete and id_paquete != self.ultimo_registro:
            print(f"🎯 Cambio detectado en pantalla: {id_paquete}")
            self._persistir_datos(id_paquete, peso_paquete, operario_detectado, estacion_detectada)
            self.ultimo_registro = id_paquete

    def iniciar_bucle(self):
        print("🚀 Escucha activa con IA Local Iniciada...")
        print("⌨️  Presiona 'q' con las ventanas activas para cerrar.")
        
        monitor_detectado = self.capturer.sct.monitors[1]
        monitor_completo = {
            "top": monitor_detectado["top"],
            "left": monitor_detectado["left"],
            "width": monitor_detectado["width"],
            "height": monitor_detectado["height"]
        }
        
        print(f"🖥️  Pantalla detectada automáticamente: {monitor_completo['width']}x{monitor_completo['height']}")
        
        while True:
            start_time = time.time()
            try:
                # Captura la región completa
                pantalla = self.capturer.capturar_region(monitor_completo)
                
                # Inferencia con YOLOv8
                resultados = self.model(pantalla, verbose=False, conf=0.15)
                
                # Renderizado dinámico de la caja predictiva (feedback visual)
                if len(resultados) > 0 and len(resultados[0].boxes) > 0:
                    pantalla_visual = resultados[0].plot()
                else:
                    pantalla_visual = pantalla.copy()
                
                # Ventana global
                cv2.imshow("Prueba Ojo IA - Vista Completa", cv2.resize(pantalla_visual, (800, 450)))
                
                # Procesamiento lógico interno del recorte extraído por la IA
                if len(resultados) > 0 and resultados[0].boxes is not None and len(resultados[0].boxes) > 0:
                    box = resultados[0].boxes[0]
                    coords = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = map(int, coords)
                    
                    recorte_ia = pantalla[y1:y2, x1:x2]
                    
                    if recorte_ia.size > 0:
                        imagen_limpia = self.processor.preprocesar_imagen(recorte_ia)
                        cv2.imshow("Ojo IA Local - Vista Recorte", imagen_limpia)
                        
                        texto_detectado = self.processor.extraer_texto_paquete(imagen_limpia)
                        self.evaluar_lectura(texto_detectado)
                else:
                    print("🔍 Buscando el panel logístico en la pantalla...")
                    
            except Exception as e:
                print(f"⚠️ Error en el ciclo: {e}")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("🛑 Parada solicitada por el usuario.")
                break
                
            # Frecuencia de muestreo controlada y fija
            time.sleep(0.5)
            
        cv2.destroyAllWindows()

if __name__ == "__main__":
    tracker = TelemetryTracker()
    tracker.iniciar_bucle()