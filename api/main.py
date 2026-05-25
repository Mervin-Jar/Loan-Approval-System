from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.health import router as health_router
from api.routes.loan import router as loan_router
from orchestration.workflow import get_compiled_workflow


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_compiled_workflow()
    yield


app = FastAPI(
    title="Agentic AI Loan Approval System",
    description="Multi-agent loan application analysis and decision API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(loan_router)
