# src/services/llm_parser.py
import json
from openai import OpenAI
from src.domain.receipt import ReceiptSchema

class LLMParser:
    def __init__(self):
        # Aponta para o Ollama local
        self.client = OpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"
        )

    def parse_receipt(self, ocr_text: str) -> ReceiptSchema:
        # Definimos o formato esperado explicitamente no prompt
        json_structure = json.dumps({
            "merchant_name": "Nome da Loja",
            "date": "DD/MM/YYYY",
            "total_amount": 0.00,
            "payment_method": "Credit Card/Cash/Debit", # <--- NOVO
            "taxes": [                                  # <--- NOVO
                {"tax_name": "TVA 5.5%", "tax_amount": 0.25}
            ],
            "items": [
                {
                    "description": "Nome do Produto",
                    "quantity": 1.0,
                    "unit_price": 0.00,                 # <--- NOVO
                    "total_price": 0.00
                }
            ]
        }, indent=2)

        try:
            resp = self.client.chat.completions.create(
                model="llama3.2",
                messages=[
                    {
                        "role": "system",
                        "content": "Você é uma API que converte recibos OCR em JSON estrito."
                    },
                    {
                        "role": "user",
                        "content": f"""
                        Analise o texto OCR e extraia os dados seguindo EXATAMENTE esta estrutura JSON:
                        {json_structure}

                        REGRAS:
                        1. Responda APENAS o JSON. Nada mais.
                        2. Se o merchant_name estiver ilegível no topo, procure no rodapé (ex: URLs, SAS).
                        3. Converta ',' para '.' nos preços.
                        4. Remova códigos SKU do início das descrições.

                        --- OCR TEXT ---
                        {ocr_text}
                        --- END ---
                        """
                    }
                ],
                # Forçamos o modo JSON (Ollama suporta isso nativamente)
                response_format={"type": "json_object"},
                temperature=0.1,
            )

            # Extraímos o texto cru (que deve ser um JSON válido)
            json_str = resp.choices[0].message.content
            
            # Validamos e convertemos para o Objeto Pydantic Manualmente
            # Se o JSON estiver errado, isso vai dar erro (e é bom que dê)
            return ReceiptSchema.model_validate_json(json_str)

        except Exception as e:
            print(f"ERRO LLM: {e}")
            # Se falhar, printa o que a LLM tentou responder para debug
            if 'json_str' in locals():
                print(f"Tentativa da LLM: {json_str}")
            raise e