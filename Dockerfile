FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apt-get update && apt-get install -y build-essential libpq-dev gcc

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --upgrade pip
RUN pip install -r backend/requirements.txt

COPY . /app

CMD ["bash", "-c", "python backend/manage.py migrate && python backend/manage.py runserver 0.0.0.0:8000"]
