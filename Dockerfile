FROM python:3.14-alpine
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY pizza_bot/ ./pizza_bot
COPY migrations/ ./migrations
CMD ["python", "-m", "pizza_bot"]
