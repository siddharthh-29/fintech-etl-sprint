import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

# Import routers (create basic APIRouter placeholders for empty ones if needed)
from src.api.routers import health, companies, screener, sectors, peers, valuation, portfolio, documents

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("uvicorn.access")

app = FastAPI(
    title="Nifty 100 Financial Analytics API",
    version="1.0.0",
    description="Institutional-grade financial analytics and screening engine API."
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} - Duration: {process_time:.4f}s")
    return response

# Include Routers under /api/v1 prefix
app.include_router(health.router, prefix="/api/v1", tags=["Health"])

# (Stubs/Routers can be mounted as they are fully implemented in subsequent days)
try:
    app.include_router(companies.router, prefix="/api/v1", tags=["Companies"])
except AttributeError:
    pass

try:
    app.include_router(screener.router, prefix="/api/v1", tags=["Screener"])
except AttributeError:
    pass

try:
    app.include_router(sectors.router, prefix="/api/v1", tags=["Sectors"])
except AttributeError:
    pass

try:
    app.include_router(peers.router, prefix="/api/v1", tags=["Peers"])
except AttributeError:
    pass

try:
    app.include_router(valuation.router, prefix="/api/v1", tags=["Valuation"])
except AttributeError:
    pass

try:
    app.include_router(portfolio.router, prefix="/api/v1", tags=["Portfolio"])
except AttributeError:
    pass

try:
    app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])
except AttributeError:
    pass


@app.get("/")
def root():
    return {"message": "Welcome to Nifty 100 Analytics API. Visit /docs for OpenAPI documentation."}