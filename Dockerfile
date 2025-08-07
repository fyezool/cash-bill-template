# Use an official Python runtime as a parent image
FROM python:3.10-slim-bullseye

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required for LaTeX and QR codes
# This step is long and will create a large layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    texlive-latex-recommended \
    texlive-fonts-recommended \
    texlive-latex-extra \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy the Python requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
COPY create_receipt.py .

# Create a mount point for the output files
VOLUME /app/output

# Set the default command to run when the container starts
# It expects the data file to be at /app/data.json
CMD [ "python", "create_receipt.py", "--data", "/app/data.json" ]
