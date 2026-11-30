FROM python:3.8-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_URL=sqlite:////data/standups.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY standup ./standup
COPY config.yaml .

RUN useradd --create-home bot && mkdir /data && chown bot /data
USER bot
VOLUME /data

CMD ["python", "-m", "standup.bot"]
