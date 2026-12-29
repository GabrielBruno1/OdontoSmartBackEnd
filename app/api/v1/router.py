from fastapi import APIRouter



from app.modules.users.router import router as user_router
from app.modules.auth.router import router as auth_router
from app.modules.imagens.router import router as imagens_router
from app.modules.clinics.router import router as clinics_router
from app.modules.patients.router import router as patients_router
from app.modules.dentists.router import router as dentists_router
from app.modules.procedures.router import router as procedures_router
from app.modules.appointments.router import router as appointments_router
from app.modules.notifications.router import router as notifications_router
from app.modules.settings.router import router as settings_router
from app.modules.audit.router import router as audit_router
from app.modules.plans.router import router as plans_router

api_router = APIRouter()


api_router.include_router(user_router)

api_router.include_router(auth_router)






api_router.include_router(imagens_router)
api_router.include_router(clinics_router)
api_router.include_router(patients_router)
api_router.include_router(dentists_router)
api_router.include_router(procedures_router)
api_router.include_router(appointments_router)
api_router.include_router(notifications_router)
api_router.include_router(settings_router)
api_router.include_router(audit_router)
api_router.include_router(plans_router)
