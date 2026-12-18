#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

python medixocare/manage.py collectstatic --no-input
python medixocare/manage.py migrate
