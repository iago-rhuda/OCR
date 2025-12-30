# OCR & LLM Receipt Processor

An intelligent system for receipt processing using **Computer Vision (YOLO + Tesseract)** and **LLM (Llama 3.2)**, orchestrated with **FastAPI** and **Docker**.

## 🚀 Features

- **Object Detection**: Isolates the receipt in the image using YOLOv8.
- **OCR (Optical Character Recognition)**: Extracts raw text using Tesseract with image enhancements (Sharpening/Thresholding).
- **Intelligent Parsing**: Uses LLM (Llama 3.2 via Ollama) to convert messy text into structured JSON.
- **Persistence**: Saves relational data (Receipt, Items, Taxes) in PostgreSQL.
- **API**: REST Endpoints via FastAPI.

## 🛠️ Prerequisites

Ensure you have installed:
1.  **[Docker Desktop](https://www.docker.com/products/docker-desktop/)** (For the Database)
2.  **[Python 3.10+](https://www.python.org/downloads/)**
3.  **[Poetry](https://python-poetry.org/docs/#installation)** (Dependency Manager)
4.  **[Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)** (Essential for Windows)
    -   *Note: Install in `C:\Program Files\Tesseract-OCR` for automatic detection.*
5.  **[Ollama](https://ollama.com/)** (To run the LLM locally)

## 📦 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/ocr-receipt-engine.git
cd ocr-receipt-engine
```

### 2. Install Python Dependencies
```bash
poetry install
```

### 3. Configure the LLM
Install Ollama and download the `llama3.2` model (lightweight and efficient):
```bash
ollama run llama3.2
# (After downloading, you can exit with /bye)
```

### 4. Configure the Database
Start the PostgreSQL and Adminer containers using Docker Compose:
```bash
docker-compose up -d
```
*Access Adminer at [http://localhost:8080](http://localhost:8080) (System: PostgreSQL, Server: db, Username: user, Password: password, DB: receipt_db)*

## 🚦 How to Run

### Start the API
```bash
poetry run uvicorn main:app --reload
```
The server will start at `http://localhost:8000`.

### Documentation (Swagger UI)
Access **[http://localhost:8000/docs](http://localhost:8000/docs)** to test the endpoints interactively.

## 📝 Usage

### Endpoint: `POST /process-receipt`

Send an image (JPEG/PNG) of a receipt.

**Example with CURL:**
```bash
curl -X 'POST' \
  'http://localhost:8000/process-receipt' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@your_receipt.jpg;type=image/jpeg'
```

**Response (JSON):**
```json
{
  "merchant_name": "Example Supermarket",
  "date": "12/12/2023",
  "total_amount": 150.50,
  "payment_method": "Credit Card",
  "items": [
    {
      "description": "Rice 5kg",
      "quantity": 1,
      "unit_price": 25.90,
      "total_price": 25.90
    }
  ],
  "taxes": [
    {
      "tax_name": "VAT",
      "tax_amount": 15.00
    }
  ]
}
```

## 🗂 Project Structure

- `src/domain`: Pydantic Schemas and SQLModel Models (Tables).
- `src/services`:
    - `image_processor.py`: YOLO, CV2 filters (Sharpening, Grayscale).
    - `ocr_service.py`: Tesseract Wrapper.
    - `llm_parser.py`: OpenAI/Ollama Client for parsing.
- `src/database.py`: DB Connection.
- `main.py`: API Entrypoint.
- `docker-compose.yml`: Infrastructure (Postgres + Adminer).

## ⚠️ Important Details

- **YOLO Model**: The system searches for `best.pt` in the root. If not found, it automatically downloads the generic `yolov8n.pt`.
- **Reset DB**: If you need to wipe the database, use the script (Caution): `poetry run python reset_db.py`.