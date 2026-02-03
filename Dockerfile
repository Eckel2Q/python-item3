FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    xvfb \
    x11vnc \
    fluxbox \
    libsdl2-2.0-0 \
    libsdl2-mixer-2.0-0 \
    libsdl2-image-2.0-0 \
    libsdl2-ttf-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Copy application code
COPY . .

# Install Python dependencies
# Note: pywin32 is Windows-only and cannot be installed on Linux
# The application is Windows-specific and needs to run on Windows
RUN pip install pygame

# Start with a shell (container-as-dev-environment)
CMD ["/bin/bash"]