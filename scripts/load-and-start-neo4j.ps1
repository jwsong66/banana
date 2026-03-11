Param(
    [string]$TarPath = "neo4j_5.14.tar"
)

Set-StrictMode -Version Latest

if(-not (Test-Path $TarPath)){
    Write-Error "File not found: $TarPath"; exit 2
}

Write-Host "Loading image from $TarPath..."
docker load -i $TarPath

Write-Host "Listing neo4j images..."
docker images neo4j --format "{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}"

Write-Host "Starting services with docker-compose..."
docker-compose up -d

Write-Host "Done. Check container status: docker ps | Select-String neo4j"
