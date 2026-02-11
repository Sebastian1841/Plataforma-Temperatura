# Imagen base oficial de Python (ligera)
FROM python:3.11-slim

# ======================
# ⚙️ CONFIGURACIÓN PYTHON
# ======================

# Evita la creación de archivos .pyc
# y fuerza salida inmediata de logs (útil para Docker)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ======================
# 📁 DIRECTORIO DE TRABAJO
# ======================

# Define el directorio de trabajo dentro del contenedor
WORKDIR /app

# ======================
# 📦 DEPENDENCIAS
# ======================

# Copia el archivo de dependencias
COPY requirements.txt .

# Instala las dependencias del proyecto
# --no-cache-dir reduce el tamaño final de la imagen
RUN pip install --no-cache-dir -r requirements.txt

# ======================
# 🧠 CÓDIGO DE LA APLICACIÓN
# ======================

# Copia todo el código fuente al contenedor
COPY . .

# ======================
# 🌐 PUERTO
# ======================

# Expone el puerto donde corre Flask
EXPOSE 5000

# ======================
# ▶️ COMANDO DE ARRANQUE
# ======================

# Ejecuta la aplicación Flask
CMD ["python", "app.py"]
