# Hugging Face Spaces Dockerfile for LLM Code Deployment System
# Based on: https://huggingface.co/docs/hub/spaces-sdks-docker

FROM python:3.9

# Create user for security
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY --chown=user ./requirements.txt requirements.txt

# Install dependencies
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy the entire application
COPY --chown=user . /app

# Create necessary directories
RUN mkdir -p /app/data

# Expose port 7860 (required for Hugging Face Spaces)
EXPOSE 7860

# Set environment variables
ENV HOST=0.0.0.0
ENV PORT=7860

# Start the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]