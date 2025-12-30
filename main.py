# main.py
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from sqlmodel import Session
import uvicorn

# Corrected imports
from src.services.image_processor import ImageProcessor
from src.services.ocr_service import OCREngine
from src.services.llm_parser import LLMParser
from src.database import init_db, get_session
# Import BOTH: Schema (read) and Table (write)
from src.domain.receipt import Receipt, ReceiptItem, ReceiptSchema, ReceiptTax 

app = FastAPI()

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def health():
    return {"status": "online", "message": "OCR Engine Ready"}

processor = ImageProcessor()
ocr = OCREngine()
parser = LLMParser()

# The Endpoint returns the Schema to the Frontend (cleaner)
@app.post("/process-receipt", response_model=ReceiptSchema)
async def process_receipt(
    file: UploadFile = File(...), 
    session: Session = Depends(get_session)
):
    content = await file.read()
    
    try:
        # 1. Visual Pipeline
        image = processor.load_image_from_bytes(content)
        processed_image = processor.process(image, debug_name=file.filename)
        text = ocr.extract_text(processed_image)
        
        # 2. AI generates the Schema (Raw data)
        # Returns a ReceiptSchema object
        schema_data = parser.parse_receipt(text)
        
        # 3. CONVERSION: Schema -> Table
        db_receipt = Receipt(
            merchant_name=schema_data.merchant_name,
            date=schema_data.date,
            total_amount=schema_data.total_amount,
            payment_method=schema_data.payment_method # <--- NEW
        )
        
        # Save Items
        for item in schema_data.items:
            db_item = ReceiptItem(
                description=item.description,
                quantity=item.quantity,
                unit_price=item.unit_price, # <--- NEW
                total_price=item.total_price,
                receipt=db_receipt
            )
            session.add(db_item)

        # Save Taxes (NEW BLOCK)
        for tax in schema_data.taxes:
            db_tax = ReceiptTax(
                tax_name=tax.tax_name,
                tax_amount=tax.tax_amount,
                receipt=db_receipt
            )
            session.add(db_tax)
            
        session.add(db_receipt)
        session.commit()
        session.refresh(db_receipt)
        
        print(f"SUCCESS: Receipt saved to DB with ID {db_receipt.id}")
        
        # Returns the data from the AI (compatible with response_model)
        return schema_data

    except Exception as e:
        print(f"FATAL ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)