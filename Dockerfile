# 1. Use a lightweight Python version
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the requirements file first (for speed)
COPY requirements.txt .

# 4. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy your application code
COPY . .

# 6. Expose the internal port
EXPOSE 80

# 7. Start the server (Host 0.0.0.0 is required for Docker)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]