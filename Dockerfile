FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY joystick.py .
CMD ["python", "-u", "joystick.py"]