FROM python:3.12-slim

WORKDIR /app

# tzdata a helyes "aktuális év"/dátum kezeléshez
ENV TZ=Europe/Budapest
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY vizallas_ingest ./vizallas_ingest

ENTRYPOINT ["python", "-m", "vizallas_ingest"]
CMD ["--mode", "current"]
