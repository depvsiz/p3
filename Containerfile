FROM docker.io/library/python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask psycopg2-binary
COPY siz_app.py /app/
COPY templates /app/templates
EXPOSE 5000
CMD ["python", "siz_app.py"]
