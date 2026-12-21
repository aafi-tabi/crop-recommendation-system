from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.auth_routes import router as auth_router
from routes.recommendation_routes import router as recommendation_router
from routes.expert_routes import router as expert_router
from routes.admin_routes import router as admin_router

app = FastAPI(title="Crop Recommendation System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth")
app.include_router(recommendation_router)
app.include_router(expert_router, prefix="/expert")
app.include_router(admin_router, prefix="/admin")