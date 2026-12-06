FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git ffmpeg mediainfo libwebp-dev && \
    rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 rthon
WORKDIR /home/rthon/777-RTHON

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=rthon:rthon . .
USER rthon

CMD ["python3", "-m", "rthon"]
