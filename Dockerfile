FROM python:3.13-slim
WORKDIR /app
COPY greeting.py app.py ./
USER 10001
EXPOSE 8080
CMD ["python", "app.py"]
