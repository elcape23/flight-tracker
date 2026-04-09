FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY flight_tracker.py .
COPY config.json .

# Run the tracker
CMD ["python", "-u", "flight_tracker.py"]
