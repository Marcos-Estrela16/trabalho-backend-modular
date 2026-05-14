# Portal de Logística Rápida - P2

Este projeto é um Sistema de Gerenciamento de Remessas que utiliza Redis para cache, filas e rate limiting.

## 🚀 Fases do Projeto

### Fase 01: Ambiente Docker
- **Redis**: Cache e Filas.
- **API**: Backend FastAPI para controle de remessas.
- **Worker**: Processador assíncrono.

### Fase 02: Camada de Cache
Implementada no endpoint `GET /logistica-lento`.
- **TTL**: 30 segundos.

### Fase 03: Fila (Produtor/Consumidor)
- **Produtor**: `POST /enviar-remessa`.
- **Consumidor**: Serviço `worker`.

### Fase 04: Analytics e Rate Limiting
- **Rate Limiting**: 10 req/min por IP.

---

## 🛠️ Como Executar
`docker compose up --build`

## 🧪 Como Testar
- **Cache**: `GET /logistica-lento`.
- **Fila**: `POST /enviar-remessa`.