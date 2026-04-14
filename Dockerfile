FROM python:3.9

# Install SUMO + system libs
RUN apt-get update && apt-get install -y \
    sumo \
    sumo-tools \
    sumo-doc \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Set SUMO path
ENV SUMO_HOME=/usr/share/sumo

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]