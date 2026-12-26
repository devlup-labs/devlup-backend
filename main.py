from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

load_dotenv()

from server.projects_website.app import projects_app
from server.main_website.app import main_app


async def health(request):
    return JSONResponse({"status": "ok"})


app = Starlette(routes=[
    Route("/health", health),
    Mount("/api/main", app=main_app),
    Mount("/api/programs", app=projects_app),
    # Keep existing main-site clients working during the Vercel rollout.
    Mount("/", app=main_app),
])
