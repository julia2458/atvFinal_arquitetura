FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY src/ ./src/

RUN pip install --no-cache-dir -e .

ENV EVENTFLOW_DATABASE_URL=sqlite:////app/data/eventflow.db
RUN mkdir -p /app/data

EXPOSE 8000

CMD ["uvicorn", "eventflow.interface.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
