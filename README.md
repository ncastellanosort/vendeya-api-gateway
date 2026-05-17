# Vendeya API Gateway — NGINX + FastAPI High Availability

Load balancer con failover automático para dos instancias de FastAPI simulando servidores Linux y Windows.

## Estructura

```
vendeya_broker/
├── nginx/
│   ├── nginx.conf              # Config estática (para deploy sin Docker)
│   ├── nginx.conf.template     # Template con variables de entorno
│   └── docker-entrypoint.sh    # Sustituye vars y arranca nginx
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       └── main.py             # FastAPI con /health y /process
├── docker-compose.yml
├── .env                        # Variables de configuración
├── .env.example                # Template para el repo
└── README.md
```

## Configuración `.env`

Antes de levantar, edita `.env` con los datos de tus servidores:

```bash
# ── Identificación de servidores ─────────────────────────
SERVER_LINUX_ID=linux           # ID que aparece en las respuestas
SERVER_WINDOWS_ID=windows

# ── IPs y puertos de los backends ───────────────────────
# Con Docker Compose (usa nombres de servicio):
BACKEND_LINUX_HOST=backend-linux
BACKEND_WINDOWS_HOST=backend-windows
BACKEND_PORT=8000

# En servidores reales, cambia a las IPs:
# BACKEND_LINUX_HOST=192.168.1.10
# BACKEND_WINDOWS_HOST=192.168.1.20

# ── NGINX ───────────────────────────────────────────────
NGINX_EXTERNAL_PORT=8080
```

## Levantar el sistema

```bash
docker compose up --build -d
```

Esto levanta 3 contenedores:

| Contenedor | Descripción |
|---|---|
| `vendeya-nginx` | Load balancer en `localhost:8080` |
| `vendeya-backend-linux` | FastAPI simulando servidor Linux |
| `vendeya-backend-windows` | FastAPI simulando servidor Windows |

## Endpoints

Todas las peticiones van contra NGINX (`localhost:8080`). NGINX las distribuye automáticamente.

### Health check

```bash
curl http://localhost:8080/health
```

Respuesta:
```json
{"status":"ok","server":"linux","health_checks":3}
```

### Procesamiento

```bash
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{"image": "base64...", "store_id": 1}'
```

Respuesta:
```json
{"status":"completed","server":"windows","processing_time_ms":187.3,"input":{...},"request_number":5}
```

Fíjate en el campo `"server"`: cambia entre `"linux"` y `"windows"` según a cuál redirigió NGINX.

### Health de NGINX

```bash
curl http://localhost:8080/nginx-health
# → NGINX OK
```

## Cómo probar el failover

### 1. Verificar que el balanceo funciona

Envía varias peticiones y observa que `server` alterna entre `linux` y `windows`:

```bash
for i in $(seq 1 10); do
  curl -s http://localhost:8080/health | jq -r '.server'
done
```

### 2. Simular caída del servidor Linux

```bash
docker stop vendeya-backend-linux
```

### 3. Comprobar failover

Vuelve a enviar peticiones — todas deben ir a `windows`:

```bash
for i in $(seq 1 5); do
  curl -s http://localhost:8080/health
done
# Todas muestran "server": "windows"
```

### 4. Recuperar el servidor Linux

```bash
docker start vendeya-backend-linux
sleep 11   # esperar a que expire fail_timeout (10s)
```

El balanceo vuelve a distribuir entre ambos servidores automáticamente.

## Parámetros de failover

En `nginx/nginx.conf.template`, dentro del bloque `upstream`:

```nginx
server ${BACKEND_LINUX_HOST}:${BACKEND_PORT} max_fails=2 fail_timeout=10s;
server ${BACKEND_WINDOWS_HOST}:${BACKEND_PORT} max_fails=2 fail_timeout=10s;
```

Estas variables se reemplazan con los valores de `.env` al iniciar el contenedor.

| Parámetro | Qué hace |
|---|---|
| `max_fails=2` | Marca el servidor como caído tras 2 fallos |
| `fail_timeout=10s` | Tiempo que espera antes de reintentar |
| `least_conn` | Estrategia: envía al servidor con menos conexiones activas |
| `proxy_next_upstream_tries 2` | Solo reintenta 1 vez más si el primer servidor falla |

## Ejecutar sin Docker

Si prefieres correrlo manualmente:

**Terminal 1 — Backend Linux:**
```bash
cd backend
pip install -r requirements.txt
SERVER_ID=linux uvicorn app.main:app --port 8000
```

**Terminal 2 — Backend Windows:**
```bash
cd backend
pip install -r requirements.txt
SERVER_ID=windows uvicorn app.main:app --port 8001
```

Luego instala NGINX, copia `nginx/nginx.conf` a `/etc/nginx/` y cambia las IPs en el `upstream` a `127.0.0.1:8000` y `127.0.0.1:8001`.

## Buenas prácticas incluidas

- **Timeouts definidos**: connect 3s, read/send 30s — evita conexiones colgadas
- **`proxy_next_upstream`**: solo reintenta en errores reales (no duplica POSTs exitosos)
- **`proxy_next_upstream_tries 2`**: máximo un reintento, evita cascada de fallos
- **`least_conn`**: mejor distribución que round-robin cuando hay requests de distinta duración
- **`keepalive`**: reutiliza conexiones TCP al backend, reduce latencia
- **`proxy_buffering off`**: respuestas en tiempo real sin buffering
- **WebSockets listos**: el bloque `/ws` maneja upgrade de conexión y timeouts de 1h
