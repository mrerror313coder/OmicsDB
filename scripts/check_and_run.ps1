<#
PowerShell readiness script for OmicsDB

Usage examples:
  # Start services and wait for backend health
  .\scripts\check_and_run.ps1

  # Start services, wait for backend, and run ETL once
  .\scripts\check_and_run.ps1 -RunEtl

Parameters:
  -TimeoutSeconds    Total seconds to wait for backend to become healthy (default 300)
  -WaitIntervalSeconds  Seconds between health checks (default 5)
  -RunEtl            If present, runs `python backend/scripts/etl.py --run-once` inside the backend container after services are up
#>
param(
    [int]$TimeoutSeconds = 300,
    [int]$WaitIntervalSeconds = 5,
    [switch]$RunEtl,
    [switch]$RunMigrations,
    [switch]$Seed
)

function Fail([string]$msg, [int]$code = 1) {
    Write-Error $msg
    exit $code
}

# Check that Docker is installed
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Fail "Docker CLI not found. Install Docker Desktop and ensure 'docker' is on your PATH." 2
}

# Bring up the compose stack
Write-Host "Starting services with docker compose..."
$up = docker compose up --build -d 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host $up
    Fail "docker compose up failed." 3
}

Write-Host "Services started; waiting for backend health..."

$deadline = (Get-Date).AddSeconds($TimeoutSeconds)
$healthy = $false

while ((Get-Date) -lt $deadline) {
    try {
        $resp = Invoke-RestMethod -Uri http://localhost:8000/health -UseBasicParsing -TimeoutSec 3
        if ($null -ne $resp -and $resp.status -eq 'ok') {
            Write-Host "Backend healthy: $($resp | ConvertTo-Json -Compress)"
            $healthy = $true
            break
        }
    } catch { }
    Write-Host "Waiting for backend... (next check in $WaitIntervalSeconds seconds)"
    Start-Sleep -Seconds $WaitIntervalSeconds
}

if (-not $healthy) {
    Write-Host "------ docker compose ps ------"
    docker compose ps
    Write-Host "------ backend logs (last 200 lines) ------"
    docker compose logs --tail 200 backend
    Fail "Backend did not become healthy within timeout ($TimeoutSeconds seconds)." 4
}

Write-Host "Backend is healthy."

if ($RunMigrations) {
    Write-Host "Running database migrations inside the backend container..."
    $migrateCmd = "python backend/scripts/run_migrations.py"
    docker compose exec -T backend bash -lc $migrateCmd
    if ($LASTEXITCODE -ne 0) {
        Fail "Migrations failed inside backend container." 6
    }
    Write-Host "Migrations applied successfully."
}

if ($Seed) {
    Write-Host "Seeding the database inside the backend container..."
    $seedCmd = "python backend/scripts/seed_db.py"
    docker compose exec -T backend bash -lc $seedCmd
    if ($LASTEXITCODE -ne 0) {
        Fail "Seeding failed inside backend container." 7
    }
    Write-Host "Seeding completed."
}

if ($RunEtl) {
    Write-Host "Running ETL once inside the backend container..."
    # Prefer docker compose exec to run inside the running container
    $execCmd = "python backend/scripts/etl.py --run-once"
    docker compose exec -T backend bash -lc $execCmd
    if ($LASTEXITCODE -ne 0) {
        Fail "ETL run failed inside backend container." 5
    }
    Write-Host "ETL run completed."
}

Write-Host "All done. You can open Streamlit at http://localhost:8501 and Neo4j at http://localhost:7474 (user: neo4j / pass)."
exit 0
