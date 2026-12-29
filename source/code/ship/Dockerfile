FROM python:3.13-slim
WORKDIR /app
# the slow part first: it is only repeated when requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service.py .
# not root: a break-in should start with as little as possible
USER 10001
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
# the square brackets matter: they let the stop signal reach Python
CMD ["python", "service.py"]
