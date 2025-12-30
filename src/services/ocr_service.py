# src/services/ocr_service.py
import pytesseract
from PIL import Image
import numpy as np
import os

class OCREngine:
    def __init__(self):
        # CAMINHO EXPLÍCITO PARA O WINDOWS
        # Se você instalou em outro lugar, ajuste esta linha.
        possible_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Users\iagor\AppData\Local\Tesseract-OCR\tesseract.exe" # Às vezes instala aqui
        ]
        
        found = False
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"DEBUG: Tesseract encontrado em: {path}")
                found = True
                break
        
        if not found:
            # Se cair aqui, você precisa instalar o Tesseract ou achar onde ele está
            raise FileNotFoundError("ERRO CRÍTICO: tesseract.exe não encontrado. Instale-o via: https://github.com/UB-Mannheim/tesseract/wiki")

    def extract_text(self, image: np.ndarray, language: str = "por") -> str:
        pil_img = Image.fromarray(image)
        
        # Mantemos a configuração PSM 4 que combinamos antes
        custom_config = r'--oem 3 --psm 4' 
        
        try:
            text = pytesseract.image_to_string(pil_img, lang=language, config=custom_config)
            return text
        except pytesseract.TesseractError as e:
            raise RuntimeError(f"Erro interno do Tesseract: {e}")