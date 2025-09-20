# FastAPI Video Overlay Application

## **Overview**

This FastAPI application allows uploading videos, generating multiple resolutions, applying text/image/video overlays, and processing them using FFmpeg.

---

## **Prerequisites**

* Python 3.9+
* pip
* PostgreSQL
* FFmpeg installed
* Optional: Docker & Docker Compose for containerized deployment

---

## **Setup & Installation**

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <your-project-directory>
cd backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

* Windows:

```bash
venv\Scripts\activate
```

* Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables (Optional)

```bash
export DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

Windows PowerShell:

```powershell
$env:DATABASE_URL="postgresql://user:password@localhost:5432/dbname"
```

### 5. Database Migrations

Run raw SQL migrations from `migrations.sql`.

---

## **Running the Application**

### 1. Locally

```bash
uvicorn app.main:app --reload
```

* Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 2. Using Docker (Optional)

Build image:

```bash
docker build -t fastapi-app .
```

Run container:

```bash
docker run -d -p 8000:8000 fastapi-app
```

Access API: [http://localhost:8000](http://localhost:8000)

### 3. Stopping

* Local: `CTRL+C`
* Docker:

```bash
docker ps
docker stop <container_id>
```

---

## **Testing the API**

* Use **Postman** or **Swagger UI**
* For overlays, use `form-data` inputs:

  * **video\_id**: integer
  * **overlay\_type**: 'text', 'image', 'video', 'watermark'
  * **content\_text**: for text overlay
  * **file**: for image/video/watermark
  * **position**: JSON string `{"x":100,"y":50}`
  * **start\_time** & **end\_time**: float seconds
  * **font\_size**, **font\_color** (for text)

---

## **OpenAPI Documentation**

* Accessible via `/docs` (Swagger UI) and `/redoc` (ReDoc) after running the app.
* You can export the OpenAPI spec in JSON/YAML from browser using **"Export"** button in Swagger UI.

---

## Demo

You can download and try a demo version of the application from the following link:

[Demo Download (Google Drive)](https://drive.google.com/drive/folders/1uSpFVxaw_TtrSz-0_Y0AqP0pLGrzlAIX?usp=sharing)
