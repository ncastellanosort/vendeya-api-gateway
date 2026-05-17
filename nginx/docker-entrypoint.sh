#!/bin/sh
# Sustituye variables de entorno en el template de nginx
# Las variables deben tener el prefijo BACKEND_ o NGINX_

# Extrae solo las variables que necesitamos para evitar corromper
# la sintaxis de nginx con otras variables del sistema
envsubst '${BACKEND_LINUX_HOST} ${BACKEND_WINDOWS_HOST} ${BACKEND_PORT}' \
    < /etc/nginx/nginx.conf.template \
    > /etc/nginx/nginx.conf

echo "NGINX config generada:"
echo "  Linux:   ${BACKEND_LINUX_HOST}:${BACKEND_PORT}"
echo "  Windows: ${BACKEND_WINDOWS_HOST}:${BACKEND_PORT}"

exec nginx -g 'daemon off;'
