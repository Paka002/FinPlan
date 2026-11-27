#!/usr/bin/env bash
# Script de build usado pelo Render (ver render.yaml)
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# O disco do plano gratuito do Render é efêmero: os dados de demonstração
# são recriados a cada deploy.
python manage.py seed
