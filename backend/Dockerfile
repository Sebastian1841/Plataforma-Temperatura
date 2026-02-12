# Imagen base: Python slim para reducir tamaño (sin herramientas extra innecesarias).
# Python 3.11 es compatible con tu stack actual.
FROM python:3.11-slim

# Evita buffering de logs (útil en Docker) y evita .pyc
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# =========================
# Dependencias de sistema
# =========================
# Estas librerías son necesarias principalmente para Chromium headless (Playwright)
# y renderizado correcto de HTML/PDF (fonts + libs gráficas).
#
# Nota:
# - `--with-deps` de Playwright también instala dependencias, pero en slim
#   es común asegurar paquetes base para evitar errores al ejecutar Chromium.
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    fonts-liberation \
    libnss3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxrandr2 \
    libxdamage1 \
    libgbm1 \
    libasound2 \
    libpangocairo-1.0-0 \
    libgtk-3-0 \
    && rm -rf /var/lib/apt/lists/*

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# =========================
# Dependencias Python
# =========================
# Copiamos primero requirements para aprovechar cache de Docker:
# si el código cambia pero requirements no, no reinstala todo.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# =========================
# Playwright + Chromium
# =========================
# Instala Chromium y dependencias necesarias para generar PDF desde HTML.
# IMPORTANTE:
# - Esto aumenta bastante el tamaño de la imagen, pero es necesario para page.pdf().
RUN playwright install --with-deps chromium

# Copiamos el resto del proyecto
COPY . .

# Puerto por defecto del backend
EXPOSE 5000

# Comando de arranque (modo simple)
# Nota: Para producción normalmente se usa gunicorn/uwsgi, pero aquí está ok para dev.
CMD ["python", "app.py"]
