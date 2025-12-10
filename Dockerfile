FROM python:3.11-slim

# Install system dependencies (if needed for Ansible modules)
RUN apt-get update && apt-get install -y --no-install-recommends \
    sshpass \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Ansible
RUN pip install --no-cache-dir ansible

# Set working directory
WORKDIR /app

# By default, just show version
CMD ["ansible-playbook", "--version"]
