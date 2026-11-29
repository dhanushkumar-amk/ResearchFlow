FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY verirag ./verirag
RUN pip install --no-cache-dir .
ENV VERIRAG_DB=/data/verirag.sqlite3
EXPOSE 8000
CMD ["uvicorn", "verirag.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
