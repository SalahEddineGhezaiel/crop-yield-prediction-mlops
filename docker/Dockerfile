FROM python:3.13-slim

WORKDIR /app

# Les bibliothèques d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Le code et le modèle (api/model/) ensuite
COPY api/ api/

EXPOSE 8000

CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]