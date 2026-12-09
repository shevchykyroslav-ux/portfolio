FROM python:3-slim

WORKDIR /app

COPY clinic/ ./clinic/
COPY main.py .

CMD ["python", "main.py"]
