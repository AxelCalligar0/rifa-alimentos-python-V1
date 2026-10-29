# Dockerfile para Producción Ligera
FROM python:3.12-slim

# Evitar generación de archivos pyc y habilitar buffering inmediato
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Directorio de trabajo
WORKDIR /app

# Copiar archivos del proyecto
COPY . /app

# Exponer el puerto del servidor
EXPOSE 8000

# Health check para orquestadores (Docker / Kubernetes)
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1

# Comando de inicio
CMD ["python", "server.py"]
