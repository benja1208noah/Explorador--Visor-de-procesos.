@echo off
echo — Compilando la aplicación —
pyinstaller --noconfirm --onefile --windowed ^
  --add-data "config.ini;." ^
  main.py

echo — Listo! El exe está en la carpeta "dist" —
pause