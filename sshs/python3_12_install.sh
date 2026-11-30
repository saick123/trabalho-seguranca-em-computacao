#!/bin/bash
set -e

# 1. Atualizar pacotes e instalar dependências para adicionar PPAs
sudo apt update
sudo apt install -y software-properties-common

# 2. Adicionar o repositório Deadsnakes (versões recentes do Python)
sudo add-apt-repository -y ppa:deadsnakes/ppa

# 3. Atualizar a lista de pacotes e instalar o Python 3.12 + módulo venv
sudo apt update
sudo apt install -y python3.12 python3.12-venv