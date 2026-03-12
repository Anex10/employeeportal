from fastapi import FastAPI
from api.routes import auth,employee
from api.logger import logger
 
app = FastAPI()
 
 
@app.get("/")
def root():
    return {"message": "FastAPI running"}
 
 
@app.get("/health")
def health():
    return {"status": "ok"}
 
 
app.include_router(auth.router)
app.include_router(employee.router)
logger.info("Application starting")