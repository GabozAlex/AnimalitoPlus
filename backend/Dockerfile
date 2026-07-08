FROM python:3.12-slim
ENV TZ=America/Caracas
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE $PORT
CMD uvicorn main:application --host 0.0.0.0 --port $PORT
