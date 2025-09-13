Despliegue 1:1 (Flask) con Docker

Resumen
- Este proyecto ya funciona con Flask + Jinja + Playwright/Selenium.
- Con el Dockerfile incluido, se puede ejecutar localmente y desplegar en un PaaS sin cambiar código.

Requisitos previos
- Docker instalado.
- Conectividad de red saliente (Selenium Manager puede descargar Chrome for Testing al primer uso si lo requiere).

Construcción local
1) Construir imagen:
   docker build -t partidos-flask .

2) Ejecutar contenedor:
   docker run --rm -p 5000:5000 partidos-flask

3) Abrir en el navegador:
   http://localhost:5000

Notas sobre Playwright/Selenium
- La imagen base ya trae Playwright y navegadores listos.
- Selenium usa webdriver.Chrome(options=...) desde el código. Con Selenium 4.x, Selenium Manager obtendrá el driver/browser compatible si lo necesita.
- Si tu PaaS bloquea descargas en runtime, considera fijar Chrome/Chromedriver en build o usar un PaaS con Docker privilegiado.

Despliegue en Render (Docker)
1) Subir el repo a Git (Render lee desde GitHub/GitLab).
2) Crear un servicio ‘Web Service’ -> ‘Use Dockerfile’.
3) Asignar puerto 5000 (Render detecta automáticamente `EXPOSE 5000`).
4) Deploy. Logs útiles: arranque de Gunicorn, errores de Playwright/Selenium.

Despliegue en Railway (Docker)
1) Nuevo proyecto -> Deploy from Repo.
2) Railway detectará Dockerfile y expondrá 5000.
3) Configurar variable PORT=5000 si la plataforma lo requiere.

Despliegue en Google Cloud Run
1) docker build -t gcr.io/PROJECT_ID/partidos-flask .
2) docker push gcr.io/PROJECT_ID/partidos-flask
3) gcloud run deploy partidos-flask --image gcr.io/PROJECT_ID/partidos-flask --platform managed --allow-unauthenticated --port 5000

Seguridad de credenciales
- Este repo contiene ficheros de soporte y `ficheros_soporte/google_credentials.json` (ignorados en `.dockerignore`).
- Si necesitas ese JSON en producción, súbelo como secreto en tu PaaS y cárgalo por variable de entorno o volumen; evita hornearlo dentro de la imagen.

Tiempos y límites
- El scraping puede tardar varios segundos; Gunicorn está configurado con timeout 300s.
- Si necesitas más concurrencia, ajusta `-w` y `--threads` en CMD del Dockerfile.

Problemas comunes
- Bloqueos por el sitio de origen (antibot): reintenta, agrega backoff o IPs distintas.
- Falta de memoria/CPU en PaaS gratuito: sube el plan o reduce concurrencia.
- Playwright/Selenium sin permisos: en PaaS con sandbox fuerte, usa un servicio que permita Docker.

