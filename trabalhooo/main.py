from fastapi import FastAPI, Depends, HTTPException, status, Request, Response
from sqlalchemy.orm import Session
from typing import List
import time
import json
import models
import schemas
from database import get_db
from redis_db import get_redis

app = FastAPI(title="Portal de Logística Rápida - P2")

# --- FASE 04: Contador de Requisições e Rate Limiting ---
@app.middleware("http")
async def rate_limiter_middleware(request: Request, call_next):
    r = get_redis()
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"
    
    # Incrementa o contador global de requisições
    r.incr("total_requisicoes")
    
    # Rate Limiting: Máximo de 10 requisições por minuto por IP
    requests = r.incr(key)
    if requests == 1:
        r.expire(key, 60)
        
    if requests > 10:
        return Response(
            content="Rate limit excedido. Tente novamente em um minuto.", 
            status_code=429
        )
    
    response = await call_next(request)
    return response

# --- FASE 02: Cache com TTL ---
@app.get("/logistica-lento", response_model=List[schemas.RemessaResponse])
def get_remessas_cacheado(response: Response, db: Session = Depends(get_db)):
    r = get_redis()
    cache_key = "lista_remessas_cache"
    
    # Tenta buscar no cache (Redis)
    cached_data = r.get(cache_key)
    
    if cached_data:
        response.headers["X-Cache"] = "HIT"
        return json.loads(cached_data)
    
    # Se não estiver no cache (MISS)
    response.headers["X-Cache"] = "MISS"
    
    # Simula uma operação lenta de banco de dados
    time.sleep(2)
    remessas = db.query(models.Remessa).all()
    
    # Converte para formato serializável e salva no Redis com TTL de 30s
    remessas_dict = [
        {"id": p.id, "titulo": p.titulo, "descricao": p.descricao, "concluida": p.concluida} 
        for p in remessas
    ]
    r.setex(cache_key, 30, json.dumps(remessas_dict))
    
    return remessas

# --- FASE 03: Fila (Produtor) ---
@app.post("/enviar-remessa", status_code=202)
def enviar_remessa(item: str):
    r = get_redis()
    remessa = {
        "id": int(time.time()),
        "item": item,
        "status": "pendente"
    }
    
    # LPUSH coloca a remessa no início da fila no Redis
    r.lpush("fila_pedidos", json.dumps(remessa))
    
    return {"message": "Remessa enviada para a fila", "remessa": remessa}

# --- CRUD ORIGINAL (Persistência no Postgres) ---
@app.get("/remessas/", response_model=List[schemas.RemessaResponse])
def read_remessas(db: Session = Depends(get_db)):
    return db.query(models.Remessa).all()

@app.post("/remessas/", response_model=schemas.RemessaResponse, status_code=201)
def create_remessa(remessa: schemas.RemessaCreate, db: Session = Depends(get_db)):
    db_remessa = models.Remessa(**remessa.model_dump())
    db.add(db_remessa)
    db.commit()
    db.refresh(db_remessa)
    
    # Limpa o cache para que a próxima leitura pegue o dado novo
    r = get_redis()
    r.delete("lista_remessas_cache")
    
    return db_remessa

# Rota de estatísticas (Consolidando Fase 04)
@app.get("/status")
def get_status():
    r = get_redis()
    return {
        "total_requisicoes_api": r.get("total_requisicoes") or 0,
        "remessas_na_fila": r.llen("fila_pedidos"),
        "info": "Use /logistica-lento para testar o cache e /enviar-pedido para testar a fila."
    }
