# devlup-backend
Core backend for DevlUp Labs — powering the main website and all flagship programs including Winter of Code and Summer of Code.

## Setup & Installation

1. Create a Virtual Environment (if not already done) and activate it:
   ```bash
   python -m venv venv
   
   # On Windows:
   .\venv\Scripts\activate
   
   # On Mac/Linux:
   source venv/bin/activate
   ```

2. Install the required dependencies from the newly generated requirements file:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

Start the FastAPI application with Uvicorn in development mode. Make sure you are in the `devlup-backend` directory and your virtual environment is active:
```bash
uvicorn main:app --reload
```

Copy `.env.sample` to `.env` and configure both databases before starting the server.
Use `/health` for the Render health check. It checks that the server responds, without querying MongoDB.

| Frontend | Local environment setting | API docs |
| --- | --- | --- |
| Main | `VITE_BACKEND_BASE_URL=http://127.0.0.1:8000/api/main` | `/api/main/docs` |
| Projects | `VITE_API_URL=http://127.0.0.1:8000/api/programs` and `VITE_USE_BACKEND=true` | `/api/programs/docs` |

For production, replace `http://127.0.0.1:8000` with the Render origin in both Vercel projects.
Unprefixed routes temporarily serve the main site for compatibility.
