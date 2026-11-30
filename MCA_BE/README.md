# MCA Syllabus RAG Backend

FastAPI backend for a syllabus-based RAG (Retrieval-Augmented Generation) assistant. It provides authentication, semester and subject browsing, faculty-only PDF uploads, vector indexing, chat answers, and per-user chat history.

## Features

- User registration and login with session IDs
- Student and faculty roles
- Faculty-only syllabus PDF upload and deletion
- PDF text extraction, chunking, embeddings, and FAISS retrieval
- Groq-powered answers grounded in indexed syllabus content
- MongoDB storage for users, sessions, chat history, and syllabus metadata
- CORS configuration for frontend origins

## Tech Stack

- Python 3.12
- FastAPI and Uvicorn
- MongoDB with Motor
- Groq and LangChain Groq integration
- FAISS and NumPy
- PyPDF
- Docker

## Project Structure

```text
MCA_BE/
├── app/
│   ├── API/                 # HTTP routes
│   ├── Services/            # RAG, PDF, chunking, and vector services
│   ├── db/                  # MongoDB connection
│   ├── model/               # Pydantic request and response models
│   ├── config.py            # Environment-backed settings
│   └── main.py              # FastAPI application (used by uvicorn and Docker)
├── data/
│   ├── <semester>/<subject>/    # Source syllabus PDFs
│   ├── syllabus_pdfs/           # Faculty-uploaded PDFs
│   └── vector_index/            # FAISS index and metadata
├── main.py                  # Minimal standalone FastAPI entry point (not the app)
├── Dockerfile
├── requirements.txt
├── .env.example             # Template for environment configuration
└── .env                     # Your local configuration (not committed)
```

## Prerequisites

- Python 3.12
- MongoDB running locally, or a MongoDB connection string
- A Groq API key

## Local Setup

Clone the repository and move into the backend folder (`MCA_BE/`):

```bash
cd MCA_BE
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in `MCA_BE/` (you can copy `.env.example`):

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=syllabus_rag
FACULTY_CODE=replace_with_a_private_faculty_code
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Your Groq API key |
| `GROQ_MODEL` | Groq model used to generate answers |
| `MONGO_URI` | MongoDB connection string |
| `MONGO_DB_NAME` | Database name |
| `FACULTY_CODE` | Secret code required to register as faculty |
| `CORS_ORIGINS` | Comma-separated list of allowed frontend origins |

Start MongoDB, then run the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

> `--reload` is for development only. Do not use it in production.

The API is available at:

- Base URL: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Docker

Build and run the backend:

```bash
cd MCA_BE
docker build -t mca-syllabus-backend .
docker run --env-file .env -p 8000:8000 mca-syllabus-backend
```

Inside a container, `localhost` refers to the container itself, so `MONGO_URI=mongodb://localhost:27017` will not reach MongoDB running on your machine. Use one of the following instead:

- **MongoDB on the host (Docker Desktop on macOS/Windows):** `MONGO_URI=mongodb://host.docker.internal:27017`
- **MongoDB on the host (Linux):** add `--add-host=host.docker.internal:host-gateway` to `docker run`, then use the same URI as above
- **MongoDB in another container:** put both containers on the same Docker network and use the MongoDB container name as the host
- **Hosted MongoDB (e.g. Atlas):** use the connection string it gives you

To keep uploaded PDFs and the FAISS index across container restarts, mount the data folder:

```bash
docker run --env-file .env -p 8000:8000 -v "$(pwd)/data:/app/data" mca-syllabus-backend
```

> Adjust the container path (`/app/data`) to match the `WORKDIR` in your `Dockerfile`.

### Run the full application with Docker Compose

From the repository root, create `MCA_BE/.env` from `.env.example` and set your Groq API key and a private faculty code. Then start MongoDB, the backend, and frontend:

```bash
cp MCA_BE/.env.example MCA_BE/.env
# Edit MCA_BE/.env with your local settings
docker compose up --build
```

Open the frontend at `http://localhost:5173`; the API is available at `http://localhost:8000`. Compose connects the backend to its MongoDB service and persists MongoDB and backend data across container restarts. Stop the services with `docker compose down`; use `docker compose down -v` only when you also intend to delete the MongoDB data volume.

## Authentication

The API uses an `X-Session-ID` header for authenticated requests.

1. Register with `POST /auth/register`.
2. Log in with `POST /auth/login`.
3. Send the returned `session_id` as `X-Session-ID` on protected requests.
4. Log out with `POST /auth/logout`.

Faculty registration requires the configured `FACULTY_CODE`. Upload and delete endpoints are available to faculty users only. Request and response schemas for every endpoint are listed in Swagger UI at `/docs`.

## API Endpoints

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Confirm that the API is running |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a student or faculty user |
| POST | `/auth/login` | Log in and receive a session ID |
| POST | `/auth/logout` | End the current session |

### Syllabus

| Method | Endpoint | Description |
|---|---|---|
| GET | `/syllabus/semesters` | List available semesters |
| GET | `/syllabus/semesters/{semester}/subjects` | List subjects for a semester |
| GET | `/syllabus/subjects` | List every semester and subject |

### Chat

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Ask a syllabus question |
| GET | `/chat/history?limit=50` | Get the user's latest chat history |
| DELETE | `/chat/history` | Clear the user's chat history |

### Faculty Uploads

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload and index a PDF syllabus |
| DELETE | `/upload/{semester}/{subject}` | Delete a syllabus and its indexed vectors |

Uploads use `multipart/form-data` with `semester`, `subject`, and `file` fields. The file must be a PDF no larger than 20 MB. In the delete URL, URL-encode `semester` and `subject` if they contain spaces or special characters.

Example upload:

```bash
curl -X POST http://localhost:8000/upload \
  -H "X-Session-ID: <your_session_id>" \
  -F "semester=1" \
  -F "subject=Data Structures" \
  -F "file=@syllabus.pdf;type=application/pdf"
```

## Data and Indexing

- Source PDFs under `data/<semester>/<subject>/` are discovered by the syllabus routes.
- Faculty uploads are stored under `data/syllabus_pdfs/<semester>/<subject>.pdf`.
- The FAISS index and metadata are stored in `data/vector_index/`.
- Replacing or deleting an uploaded PDF updates or removes its indexed vectors.

## Security Notes

- Keep `.env` out of version control (add it to `.gitignore`) and commit only `.env.example`.
- Use a private, environment-specific faculty code and Groq API key. Rotate any key that has been committed or shared.
- Restrict `CORS_ORIGINS` to trusted frontend URLs in production.
- Serve the API over HTTPS in production, since session IDs are sent in a header.
- The current implementation uses server-side session IDs stored in MongoDB; the header is not a signed token.