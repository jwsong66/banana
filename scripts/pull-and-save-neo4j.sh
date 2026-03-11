#!/usr/bin/env bash
set -euo pipefail

# Pull neo4j image and save to tarball
IMAGE=neo4j:5.14
OUT=neo4j_5.14.tar

echo "Pulling ${IMAGE}..."
docker pull "${IMAGE}"

echo "Saving ${IMAGE} to ${OUT}..."
docker save -o "${OUT}" "${IMAGE}"

echo "Saved: ${OUT} (size=$(stat -c%s "${OUT}") bytes)"
echo "SHA256:" 
sha256sum "${OUT}"

echo "Done. Transfer ${OUT} to the target machine (scp/usb/rsync)."
