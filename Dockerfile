FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir .

COPY bot/ bot/

CMD ["uvicorn", "bot.main:app", "--host", "0.0.0.0", "--port", "8080"]
