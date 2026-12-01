#!/bin/bash

set -e

SERVICE="server"

if ! docker compose ps --status running "$SERVICE" | grep -q "$SERVICE"; then
    echo "Container non attivo, avvio Docker Compose..."
    docker compose up -d "$SERVICE"
else
    echo "Container già attivo."
fi

docker compose exec "$SERVICE" bash
