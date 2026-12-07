FROM python:3.12-slim
WORKDIR /app
COPY agent.py server.py ./
COPY data ./data
COPY static ./static
ENV HOST=0.0.0.0 PORT=8000 PYTHONDONTWRITEBYTECODE=1
RUN useradd --create-home appuser
USER appuser
EXPOSE 8000
CMD ["python", "server.py"]
