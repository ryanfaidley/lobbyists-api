FROM python:3.11-slim

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY main.py .

# Copy the SQLite database into the image
# (Place opensecretslobbying.sqlite in data/ relative to this Dockerfile)
COPY data/ data/

# Expose port 7860 (required by Hugging Face Spaces)
EXPOSE 7860

# Run the API
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
