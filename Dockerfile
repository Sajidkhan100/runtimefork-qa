FROM python:3.12-slim
WORKDIR /app
COPY src src
COPY static static
COPY data data
ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
EXPOSE 8000
CMD ["python","-m","runtimefork.server","--host","0.0.0.0"]
