FROM python:3.12-slim
ENV TZ=America/Caracas
ENV PORT=${PORT:-8000}
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE $PORT
HEALTHCHECK --interval=30s --timeout=3s CMD curl -f http://localhost:$PORT/api/health || exit 1
CMD uvicorn main:application --host 0.0.0.0 --port $PORT
