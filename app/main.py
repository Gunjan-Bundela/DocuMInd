# from fastapi import FastAPI
# from app.config import get_settings
# from app.database import check_database_connection



# settings = get_settings()

# app = FastAPI(
#     title=settings.app_name,
#     debug=settings.debug,
#     version="0.1.0",
# )


# @app.get("/")
# async def root() -> dict[str, str]:
#     return {
#         "message": "DocuMind API is running",
#         "environment": settings.app_env,
#     }


# @app.get("/health")
# async def health_check() -> dict[str, str | bool]:
#     database_ready = await check_database_connection()

#     return {
#         "status": "ok",
#         "database": database_ready,
#     }

# # app/main.py starts     ↓
# # loads settings from app/config.py      ↓
# # creates FastAPI app
# # app/database.py uses same settings to create DB engine      ↓



from fastapi import FastAPI
from app.config import get_settings
from app.database import check_database_connection
from app.api.routes.documents import router as documents_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="0.1.0",
)

app.include_router(documents_router)

@app.get("/")
async def root():
    return {"message": "hello"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}

