FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/

EXPOSE 8000

# Pass GROQ_API_KEY at runtime: docker run -e GROQ_API_KEY=... -p 8000:8000 slide-quiz-ai
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
