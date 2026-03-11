#!/usr/bin/env bash
set -euo pipefail

# Usage:
# Place neo4j_5.14.tar in this directory (or pass path as first arg), then run this script.

TARPATH=${1:-neo4j_5.14.tar}

if [ ! -f "$TARPATH" ]; then
  echo "File not found: $TARPATH"
  exit 2
fi

echo "Loading image from $TARPATH..."
docker load -i "$TARPATH"

echo "Listing neo4j images..."
docker images neo4j --format '{{.Repository}}:{{.Tag}}\t{{.ID}}\t{{.Size}}'

echo "Starting services with docker-compose..."
docker-compose up -d

echo "Done. Check container status: docker ps | grep neo4j"
