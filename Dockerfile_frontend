# Use a base image
FROM ubuntu:22.04

# Install Python and Perl
# We also clean up apt lists to reduce image size
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    perl \
    vim-tiny \
    wget \
    gcc \
    make \
    tar \
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory
WORKDIR /app

COPY requirements.txt /app

# Install any needed packages specified in requirements.txt
RUN pip install -r requirements.txt

# Copy the server script
COPY cefr_app.py .

# Add this line at the very end of your Dockerfile
CMD ["streamlit", "run", "cefr_app.py", "--server.port=8080", "--server.address=0.0.0.0"]
