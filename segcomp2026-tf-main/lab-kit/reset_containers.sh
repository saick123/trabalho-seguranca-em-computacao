#!/bin/bash

# Para imediatamente se algum comando falhar
set -e

echo "Reseting netcheck, secnote e juice-shop..."

docker compose up -d --build --force-recreate --no-deps netcheck secnote juice-shop

echo "Reset Finished!"
