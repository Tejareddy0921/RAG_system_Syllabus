# MCA Syllabus Frontend

React and Vite frontend for the MCA Syllabus RAG application. It provides student and faculty portals, authentication, syllabus browsing, RAG chat, and faculty PDF management.

## Features

- Student and faculty registration
- Session-based login and logout
- Student syllabus chat with semester filtering
- Answer source display with subject, semester, page, and text snippet
- Faculty syllabus upload and deletion
- Semester and subject browsing
- Responsive portal layout
- Persistent session and role storage in browser local storage

## Tech Stack

- React 19
- Vite 8
- JavaScript and JSX
- Plain CSS
- Oxlint

## Project Structure

```text
MCA_FE/
└── MCA_Syllabus/
    ├── src/
    │   ├── mca/
    │   │   ├── login.jsx
    │   │   ├── Register.jsx
    │   │   ├── StudentHome.jsx
    │   │   ├── FacultyDashboard.jsx
    │   │   ├── navbar.jsx
    │   │   └── uploaded syllabus.jsx
    │   ├── CSS/
    │   ├── App.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── public/
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js
    └── .env                 # Optional local configuration (not committed)
```

## Prerequisites

- Node.js 20.19 or newer (or 22.12+), as required by recent Vite versions. Check the `engines` field of your installed Vite if unsure.
- npm
- The MCA backend (`MCA_BE`) running on port `8000`, or a reachable deployed backend. See the backend README for setup.

## Local Setup

Clone the repository and move into the frontend folder:

```bash
cd MCA_FE/MCA_Syllabus
npm install
npm run dev
```

Open the URL printed by Vite, normally:

```text
http://localhost:5173
```

The frontend uses `http://localhost:8000` by default. To use another backend, create a `.env` file in `MCA_FE/MCA_Syllabus/`:

```dotenv
VITE_API_URL=http://localhost:8000
```

Restart the Vite development server after changing environment variables.

> Only variables prefixed with `VITE_` are exposed to the browser. Never put secrets in this file, because everything in it ends up in the built JavaScript.

## Available Scripts

```bash
npm run dev      # Start the Vite development server
npm run build    # Create a production build in dist/
npm run preview  # Preview the production build locally
npm run lint     # Run Oxlint
```

Run the build and lint checks before committing frontend changes:

```bash
npm run lint
npm run build
```

## Backend Integration

The frontend calls the FastAPI backend using `VITE_API_URL` with `http://localhost:8000` as the fallback.

Protected requests send the session ID in the `X-Session-ID` header (HTTP headers are case-insensitive, so `x-session-id` works too):

```http
X-Session-ID: <session_id>
```

The session ID and role are stored in local storage under:

- `session_id`
- `user_role`

The backend must allow the frontend's origin in its `CORS_ORIGINS` setting. For local development this means including `http://localhost:5173`.

## Main Pages

### Login

- Signs in students and faculty
- Stores the returned session ID and role
- Links to account registration

### Registration

- Registers a `student` or `faculty` account
- Requires a faculty code for faculty registration
- Displays API validation and connection errors

### Student Home

- Loads available semesters from the backend
- Filters chat questions by one semester or searches all semesters
- Sends questions to `/chat`
- Displays assistant answers and retrieved source details

### Faculty Dashboard

- Lists uploaded syllabi
- Uploads a PDF with semester and subject fields (PDF only, maximum 20 MB, enforced by the backend)
- Deletes uploaded syllabus PDFs
- Restricted by the backend's faculty role check

## API Usage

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

## Production Build

```bash
npm run build
npm run preview   # optional: check the build locally
```

The generated static files are written to `dist/`. Deploy `dist/` on any static web host.

Set `VITE_API_URL` to the deployed backend URL **at build time**, because Vite embeds it into the bundle. Changing it later requires a rebuild.

Remember to add the deployed frontend URL to the backend's `CORS_ORIGINS`, and serve both over HTTPS.

### Docker

The frontend Dockerfile is in `MCA_FE/`. From that directory, build and run the image:

```bash
docker build \
  --build-arg VITE_API_URL=https://your-backend.example.com \
  -t mca-syllabus-frontend .
docker run --rm -p 8080:80 mca-syllabus-frontend
```

Open `http://localhost:8080`. `VITE_API_URL` is embedded during the image build, so rebuild the image to change the backend URL. For local development with the backend running on the host, use `--build-arg VITE_API_URL=http://localhost:8000`.

## Development Notes

- The app currently performs navigation through React state rather than a routing library. Because there are no client-side URL routes, no special `index.html` fallback configuration is needed on the host. If you add a router later, configure the host to serve `index.html` for unknown paths.
- A session in local storage determines whether the app shows login or an authenticated dashboard.
- The session ID is stored in local storage, so any XSS vulnerability could expose it. Avoid rendering untrusted HTML (for example, answer text or source snippets) with `dangerouslySetInnerHTML`.