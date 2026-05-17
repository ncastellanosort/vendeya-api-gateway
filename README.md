# Vendeya API Gateway — NGINX Load Balancer con Failover

NGINX como load balancer apuntando a dos servidores FastAPI reales (Linux y Windows) con failover automático. NGINX corre en un contenedor Docker.

## Estructura

```
vendeya_broker/
├── .env                        ← IPs de los backends
├── docker-compose.yml
├── nginx/
│   ├── nginx.conf.template     ← Template con variables
│   └── docker-entrypoint.sh    ← Genera nginx.conf y arranca
└── README.md
```

## Configuración

Editá `.env` con las IPs de tus servidores:

```bash
BACKEND_LINUX_HOST=192.168.40.94
BACKEND_WINDOWS_HOST=192.168.40.94
BACKEND_PORT=8001
NGINX_EXTERNAL_PORT=8080
```

## Levantar

```bash
docker compose up -d
```

NGINX queda escuchando en `localhost:8080`.

## Probar

```bash
curl http://localhost:8080/health
curl -X POST http://localhost:8080/process -H "Content-Type: application/json" -d '{}'
curl http://localhost:8080/nginx-health
```

## Failover

| Parámetro | Valor |
|---|---|
| `max_fails=2` | Marca el servidor como caído tras 2 fallos |
| `fail_timeout=10s` | Espera 10s antes de reintentar |
| `least_conn` | Balancea al servidor con menos conexiones |
| `proxy_next_upstream_tries 2` | Solo 1 reintento, evita cascada de fallos |
