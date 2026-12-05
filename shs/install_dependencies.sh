#!/bin/bash
set -e

sudo -v

echo "=== 1/3: Instalando Docker ==="
bash ./docker_install.sh

echo "=== 2/3: Instalando Python 3.12 ==="
bash ./python3_12_install.sh

echo "=== 3/3: Instalando Ollama ==="
bash ./ollama_install.ssh

echo "=== Tudo instalado com sucesso! ==="