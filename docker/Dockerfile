FROM python:3.10-slim

WORKDIR /app

ENV FLASK_PORT=8000 \
	STREAMLIT_PORT=8501 \
	PYTHONUNBUFFERED=1

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x docker/run.sh

EXPOSE 8000 8501

CMD ["bash", "docker/run.sh"]
