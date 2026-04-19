from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .api import users, auth, messages

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API для мессенджера с сохранением истории",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # todo: указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}


app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(messages.router, prefix="/api/messages", tags=["Messages"])


@app.get("/")
async def root():
    return {
        "message": "Welcome to Messenger API",
        "docs": "/docs"
    }