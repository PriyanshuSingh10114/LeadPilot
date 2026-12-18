FROM python:3.11-slim
WORKDIR /service
COPY backend/requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY backend backend
COPY prompts prompts
COPY supabase supabase
COPY evaluation/results evaluation/results
CMD ["sh","-c","exec python -m uvicorn backend.main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
