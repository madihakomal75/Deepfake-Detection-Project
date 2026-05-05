# 1. Use a slim Python image to keep the "Box" light
FROM python:3.9-slim

# 2. Set the working directory
WORKDIR /app

# 3. Best practices for Python in Docker
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 4. Install system dependencies for Librosa
# libsndfile1 is required to read .wav files inside Linux
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# 5. Upgrade pip to prevent connection/timeout issues
RUN pip install --no-cache-dir --upgrade pip

# 6. Install the CPU-ONLY version of Torch
# This avoids the 900MB GPU download and solves the timeout error
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# 7. Install the remaining requirements
# We do this before COPY . . so Docker caches the install
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

# 8. Copy your code and models into the container
COPY . .

# 9. Expose the FastAPI port
EXPOSE 8000

# 10. Start the application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]