FROM python:3.14-slim

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py .

EXPOSE 8080
CMD ["python3", "service.py"]
