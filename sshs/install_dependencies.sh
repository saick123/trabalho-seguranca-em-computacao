#!/bin/bash
set -e

sudo -v

echo "=== 1/3: Instalando Docker ==="
bash ./instalar_docker.sh

echo "=== 2/3: Instalando Python 3.12 ==="
bash ./instalar_python312.sh

echo "=== 3/3: Instalando Ollama ==="
bash ./instalar_ollama.sh

echo "=== Tudo instalado com sucesso! ==="