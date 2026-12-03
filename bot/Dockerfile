FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ld_bot ./ld_bot
COPY data ./data
COPY assets ./assets
ENV DATA_DIR=/app/data ASSETS_DIR=/app/assets DB_PATH=/app/state/lightdetailing.db HTTP_HOST=0.0.0.0 HTTP_PORT=8813
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8813
CMD ["python", "-m", "ld_bot.main"]
