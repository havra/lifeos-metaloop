FROM python:3.12-slim
ENV TZ=America/Los_Angeles PYTHONUNBUFFERED=1 LIFEOS_CONFIG=/app/config/config.yaml
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir . && mkdir -p /app/data
EXPOSE 8787
CMD ["python", "-m", "lifeos.scheduler"]
