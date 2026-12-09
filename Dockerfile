FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOST=0.0.0.0 TZ=America/Fortaleza
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
RUN groupadd --gid 1000 concurso && useradd --uid 1000 --gid 1000 --no-create-home concurso
COPY --chown=concurso:concurso sistema/ /app/sistema/
COPY --chown=concurso:concurso seeds/ /app/seeds/
RUN mkdir -p /app/dados /app/materiais && chown -R concurso:concurso /app/dados /app/materiais
USER concurso
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/health',timeout=3)"
CMD ["python", "sistema/servidor.py", "--host", "0.0.0.0", "--port", "8765"]
