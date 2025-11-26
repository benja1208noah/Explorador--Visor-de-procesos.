FROM python:3.12-slim

# Instalar dependencias necesarias para PyInstaller
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Carpeta de trabajo
WORKDIR /app

# Copiar todo
COPY . /app

# Instalar requirements
RUN pip install --no-cache-dir -r requirements.txt

# Instalar PyInstaller
RUN pip install pyinstaller

# Compilar el .exe
RUN pyinstaller --onefile --windowed main.py

# Copiar el ejecutable a una carpeta accesible
# Cuando ejecutes el contenedor, esta será la carpeta donde montes tu host
CMD ["bash", "-c", "cp dist/main /output/"]
