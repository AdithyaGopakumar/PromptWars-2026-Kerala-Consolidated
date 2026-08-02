"""
API v1 router — aggregates all module routers for RecoveryAI.
"""

from fastapi import APIRouter

from app.modules.system.router import router as system_router
from app.modules.auth.router import router as auth_router
from app.modules.companion.router import router as companion_router
from app.modules.crisis.router import router as crisis_router
from app.modules.interventions.router import router as interventions_router
from app.modules.education.router import router as education_router
from app.modules.caregiver.router import router as caregiver_router
from app.modules.safety.router import router as safety_router
from app.modules.voice.router import router as voice_router

v1_router = APIRouter(prefix="/api/v1")

# Register all RecoveryAI domain routers
v1_router.include_router(system_router)
v1_router.include_router(auth_router)
v1_router.include_router(companion_router)
v1_router.include_router(crisis_router)
v1_router.include_router(interventions_router)
v1_router.include_router(education_router)
v1_router.include_router(caregiver_router)
v1_router.include_router(safety_router)
v1_router.include_router(voice_router)
