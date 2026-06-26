# Módulo de arquitectura del core de telemetría
# core/capturer.py
import mss
import numpy as np
import cv2

class ScreenCapturer:
    def __init__(self):
        # Inicializamos el motor de mss para capturas de pantalla de bajo nivel
        self.sct = mss.mss()

    def capturar_region(self, coordenadas):
        """
        Captura una región específica de la pantalla (Bounding Box).
        coordenadas: dict con las claves 'top', 'left', 'width', 'height'
        Devuelve la imagen en formato matricial BGR listo para OpenCV.
        """
        # Captura rápida de la región delimitada
        screenshot = self.sct.grab(coordenadas)
        
        # Convertimos los píxeles a una matriz NumPy (formato BGRA por defecto en mss)
        frame = np.array(screenshot)
        
        # Convertimos de BGRA a BGR puro (quitamos el canal alfa que OpenCV no necesita aquí)
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
        
        return frame_bgr