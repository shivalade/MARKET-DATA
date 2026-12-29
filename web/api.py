import json
import logging
import os
from pathlib import Path

import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE","settings"); django.setup()
from django.conf import settings
from django.contrib.auth import authenticate,get_user_model
from django.core import signing
from fastapi import FastAPI,Depends,HTTPException,Query
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
app=FastAPI(title="Price forecast API"); bearer=HTTPBearer()

allowed_origins=[origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS","http://localhost:3000,http://127.0.0.1:3000").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET","POST","OPTIONS"],
    allow_headers=["Authorization","Content-Type"],
)

logger=logging.getLogger("price_forecast.api")
class Login(BaseModel):
    username:str
    password:str
@app.post("/api/token")
def token(body:Login):
    u=authenticate(username=body.username,password=body.password)
    if not u: raise HTTPException(401,"Wrong username or password")
    return {"access_token":signing.dumps(u.pk,salt="api"),"token_type":"bearer"}
def user(c=Depends(bearer)):
    try: pk=signing.loads(c.credentials,salt="api",max_age=3600)
    except signing.BadSignature: raise HTTPException(401,"Invalid or expired token")
    if not get_user_model().objects.filter(pk=pk,is_active=True).exists(): raise HTTPException(401,"Account unavailable")
@app.get("/api/forecast",dependencies=[Depends(user)])
def forecast(months:int=Query(12,ge=1,le=12)):
    d=json.loads((settings.BASE_DIR/"forecast.json").read_text())
    logger.info("forecast_requested months=%s model=%s",months,d["model"])
    return {"model":d["model"],"forecast":d["forecast"][:months]}

@app.get("/api/forecast/status")
def forecast_status():
    forecast_file=Path(settings.BASE_DIR/"forecast.json")
    d=json.loads(forecast_file.read_text())
    return {
        "model":d["model"],
        "mape":d["mape"],
        "forecast_months":len(d["forecast"]),
        "generated_file":forecast_file.name,
        "updated_at":d.get("generated_at"),
    }

@app.get("/api/health")
def health():
    forecast_file=Path(settings.BASE_DIR/"forecast.json")
    if not forecast_file.exists():
        raise HTTPException(503,"Forecast output is unavailable")
    return {"status":"ok","forecast_available":True}
