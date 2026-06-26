# core/processor.py
import cv2
import numpy as np
import easyocr

class ImageProcessor:
    def __init__(self):
        print("📥 Inicializando motor de lectura EasyOCR...")
        # Cargamos el lector optimizado
        self.reader = easyocr.Reader(['es', 'en'], gpu=False)

    def preprocesar_imagen(self, imagen_recorte):
        """
        Optimizado para evitar el ruido de fuentes digitales (ClearType) en pantallas high-res.
        """
        if imagen_recorte is None or imagen_recorte.size == 0:
            return imagen_recorte

        # 1. Pasar a escala de grises
        gris = cv2.cvtColor(imagen_recorte, cv2.COLOR_BGR2GRAY)
        
        # 2. Reescalado x3 (Engordamos los píxeles de las letras para que EasyOCR no invente)
        alto, ancho = gris.shape
        gris_grande = cv2.resize(gris, (ancho * 3, alto * 3), interpolation=cv2.INTER_CUBIC)
        
        # 3. Suavizado sutil para limpiar los dientes de sierra de los píxeles
        desenfocado = cv2.GaussianBlur(gris_grande, (3, 3), 0)
        
        # 4. Umbralizado de Otsu (Binarización automática basada en el contraste real del panel)
        # Esto calcula el umbral perfecto entre el fondo gris/azul oscuro y las letras claras
        _, binaria = cv2.threshold(desenfocado, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # NOTA DE CONTROL: Si ves que las letras se emborronan, podemos probar a devolver 
        # directamente 'gris_grande' sin binarizar, ya que EasyOCR maneja muy bien el gris nativo.
        return binaria

    def extraer_texto_paquete(self, imagen_preprocesada):
        """
        Pasa la imagen limpia por el OCR y devuelve las líneas de texto extraídas.
        """
        try:
            # Le pedimos a EasyOCR que lea el bloque binarizado
            resultados = self.reader.readtext(imagen_preprocesada, detail=0)
            return resultados
        except Exception as e:
            print(f"⚠️ Error en EasyOCR: {e}")
            return []