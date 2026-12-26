FROM python:3.12-slim
WORKDIR /app
COPY rawhttp rawhttp
COPY public public
USER nobody
EXPOSE 8080
CMD ["python", "-m", "rawhttp", "--host", "0.0.0.0", "--log-file", "/tmp/server.log"]
