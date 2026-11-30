# MCA Syllabus RAG

An AI-powered syllabus assistant for MCA students and faculty. Faculty upload syllabus PDFs, the backend indexes them, and students ask questions in a chat interface and get answers grounded in the syllabus, with the source subject, semester and page shown for every answer.

The project has two parts:

| Part | Folder | Stack |
|---|---|---|
| Backend | `MCA_BE/` | FastAPI, MongoDB, FAISS, Groq |
| Frontend | `MCA_FE/MCA_Syllabus/` | React 19, Vite 8 |

## Features

**For everyone**
- Student and faculty registration
- Session-based login and logout
- Semester and subject browsing

**For students**
- Chat with the syllabus, filtered by one semester or across all semesters
- Answers show their sources (subject, semester, page and text snippet)
- Per-user chat history

**For faculty**
- Upload syllabus PDFs with semester and subject
- Delete uploaded syllabi (their indexed vectors are removed too)
- Faculty registration is protected by a secret faculty code

## How It Works

```text
Faculty uploads PDF
        |
        v
  Extract text (PyPDF)  ->  Split into chunks  ->  Create embeddings  ->  Store in FAISS
                                                                                |
Student asks a question                                                         |
        |                                                                       |
        v                                                                       v
  Embed the question  ->  Retrieve the closest chunks (optionally one semester)
                                        |
                                        v
                     Groq LLM answers using only those chunks
                                        |
                                        v
                      Answer + sources shown in the chat
```

## Tech Stack

**Backend**
- Python 3.12
- FastAPI and Uvicorn
- MongoDB with Motor
- Groq and LangChain Groq integration
- FAISS and NumPy
- PyPDF
- Docker

**Frontend**
- React 19
- Vite 8
- JavaScript and JSX
- Plain CSS
- Oxlint

## Project Structure

```text
.
├── MCA_BE/                          # Backend (FastAPI)
│   ├── app/
│   │   ├── API/                     # HTTP routes
│   │   ├── Services/                # RAG, PDF, chunking, and vector services
│   │   ├── db/                      # MongoDB connection
│   │   ├── model/                   # Pydantic request and response models
│   │   ├── config.py                # Environment-backed settings
│   │   └── main.py                  # FastAPI application (used by uvicorn and Docker)
│   ├── data/
│   │   ├── <semester>/<subject>/    # Source syllabus PDFs
│   │   ├── syllabus_pdfs/           # Faculty-uploaded PDFs
│   │   └── vector_index/            # FAISS index and metadata
│   ├── main.py                      # Minimal standalone entry point (not the app)
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example                 # Template for environment configuration
│   └── .env                         # Your local configuration (not committed)
│
├── MCA_FE/
│   └── MCA_Syllabus/                # Frontend (React + Vite)
│       ├── src/
│       │   ├── mca/
│       │   │   ├── login.jsx
│       │   │   ├── Register.jsx
│       │   │   ├── StudentHome.jsx
│       │   │   ├── FacultyDashboard.jsx
│       │   │   ├── navbar.jsx
│       │   │   └── uploaded syllabus.jsx
│       │   ├── CSS/
│       │   ├── App.jsx
│       │   ├── main.jsx
│       │   └── index.css
│       ├── public/
│       ├── index.html
│       ├── package.json
│       ├── package-lock.json
│       ├── vite.config.js
│       └── .env                     # Optional local configuration (not committed)
│
└── README.md
```

## Prerequisites

- Python 3.12
- Node.js 20.19 or newer (or 22.12+), as required by recent Vite versions, and npm
- MongoDB running locally, or a MongoDB connection string
- A Groq API key

## Quick Start

You need two terminals: one for the backend and one for the frontend. Start the backend first.

### 1. Backend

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

### 2. Frontend

```bash
cd MCA_FE/MCA_Syllabus
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

The frontend uses `http://localhost:8000` by default. To use another backend, create a `.env` file in `MCA_FE/MCA_Syllabus/`:

```dotenv
VITE_API_URL=http://localhost:8000
```

Restart the Vite development server after changing environment variables.

> Only variables prefixed with `VITE_` are exposed to the browser. Never put secrets in this file, because everything in it ends up in the built JavaScript.

### 3. First Run Checklist

1. Make sure `http://localhost:5173` is listed in the backend's `CORS_ORIGINS`.
2. Register a **faculty** account using your `FACULTY_CODE`.
3. Log in as faculty and upload a syllabus PDF with a semester and subject.
4. Register a **student** account, log in, and ask a question about the uploaded syllabus.

## How to Get the Faculty Code

The faculty code is not issued by any service. You create it yourself:

1. Choose a hard-to-guess string, or generate one:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(8))"
   ```
2. Put it in `MCA_BE/.env` as `FACULTY_CODE=<your code>` and restart the backend.
3. Share it privately with real faculty members only.

If the code leaks, change it and restart the backend. Existing faculty accounts keep working, and only new registrations need the new code.

## Authentication

The API uses an `X-Session-ID` header for authenticated requests.

1. Register with `POST /auth/register`.
2. Log in with `POST /auth/login`.
3. Send the returned `session_id` as `X-Session-ID` on protected requests.
4. Log out with `POST /auth/logout`.

```http
X-Session-ID: <session_id>
```

Faculty registration requires the configured `FACULTY_CODE`. Upload and delete endpoints are available to faculty users only. Request and response schemas for every endpoint are listed in Swagger UI at `/docs`.

On the frontend, the session ID and role are stored in the browser's local storage under `session_id` and `user_role`.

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

## Frontend Pages and API Usage

### Pages

| Page | What it does |
|---|---|
| Login | Signs in students and faculty, stores the returned session ID and role, links to registration |
| Registration | Registers a `student` or `faculty` account, requires the faculty code for faculty, shows API validation and connection errors |
| Student Home | Loads semesters, filters questions by one semester or all, sends questions to `/chat`, shows answers with retrieved sources |
| Faculty Dashboard | Lists uploaded syllabi, uploads PDFs with semester and subject, deletes uploaded PDFs (restricted by the backend's faculty role check) |

### UI feature to endpoint map

| UI feature | Backend endpoint |
|---|---|
| Register | `POST /auth/register` |
| Login | `POST /auth/login` |
| Sign out | Removes the local session and role; the backend also provides `POST /auth/logout` |
| Load semesters | `GET /syllabus/semesters` |
| Ask a question | `POST /chat` |
| List all semesters and subjects (faculty syllabus list) | `GET /syllabus/subjects` |
| Upload PDF | `POST /upload` |
| Delete PDF | `DELETE /upload/{semester}/{subject}` |

## Data and Indexing

- Source PDFs under `data/<semester>/<subject>/` are discovered by the syllabus routes.
- Faculty uploads are stored under `data/syllabus_pdfs/<semester>/<subject>.pdf`.
- The FAISS index and metadata are stored in `data/vector_index/`.
- Replacing or deleting an uploaded PDF updates or removes its indexed vectors.
- MongoDB stores users, sessions, chat history, and syllabus metadata.

## Docker (Backend)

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

## Production

### Frontend build

```bash
cd MCA_FE/MCA_Syllabus
npm run build
npm run preview   # optional: check the build locally
```

The generated static files are written to `dist/`. Deploy `dist/` on any static web host.

Set `VITE_API_URL` to the deployed backend URL **at build time**, because Vite embeds it into the bundle. Changing it later requires a rebuild.

### Checklist

- Add the deployed frontend URL to the backend's `CORS_ORIGINS`.
- Serve both frontend and backend over HTTPS.
- Run Uvicorn without `--reload`.
- Use a hosted or properly secured MongoDB.

## Development Commands

**Frontend** (run in `MCA_FE/MCA_Syllabus/`)

```bash
npm run dev      # Start the Vite development server
npm run build    # Create a production build in dist/
npm run preview  # Preview the production build locally
npm run lint     # Run Oxlint
```

Run the lint and build checks before committing frontend changes:

```bash
npm run lint
npm run build
```

**Backend** (run in `MCA_BE/`)

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Development Notes

- The frontend performs navigation through React state rather than a routing library. Because there are no client-side URL routes, no special `index.html` fallback configuration is needed on the host. If you add a router later, configure the host to serve `index.html` for unknown paths.
- A session in local storage determines whether the app shows login or an authenticated dashboard.
- `MCA_BE/main.py` at the project root is a minimal standalone entry point. The real application is `app/main.py`, which is what Uvicorn and Docker use.

## Security Notes

- Keep `.env` files out of version control (add them to `.gitignore`) and commit only `.env.example`.
- Use a private, environment-specific faculty code and Groq API key. Rotate any key that has been committed or shared.
- Restrict `CORS_ORIGINS` to trusted frontend URLs in production.
- Serve the API over HTTPS in production, since session IDs are sent in a header.
- The backend uses server-side session IDs stored in MongoDB; the header is not a signed token.
- The session ID is stored in the browser's local storage, so any XSS vulnerability could expose it. Avoid rendering untrusted HTML (for example, answer text or source snippets) with `dangerouslySetInnerHTML`.

## Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| Browser shows a CORS error | Add the frontend origin (for example `http://localhost:5173`) to `CORS_ORIGINS` in the backend `.env` and restart the backend |
| Frontend cannot reach the API | Check that the backend is running on port 8000 and that `VITE_API_URL` is correct, then restart `npm run dev` |
| "Invalid faculty code" on registration | The code must match `FACULTY_CODE` in the backend `.env` exactly; restart the backend after editing `.env` |
| Backend cannot connect to MongoDB (Docker) | Do not use `localhost` inside a container; see the Docker section above |
| PDF upload fails with "no readable text" | The PDF is probably scanned images with no text layer; use a text-based PDF |
| Student gets 403 on upload | Expected: only faculty accounts can upload or delete syllabi |
| Answers say "I could not find this in the syllabus" | The topic is not in the uploaded PDFs, or no PDF has been uploaded for the selected semester |