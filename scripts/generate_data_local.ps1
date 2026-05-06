$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $ProjectRoot

try {
    python jobs/generate_data.py
    if ($LASTEXITCODE -ne 0) {
        throw "Local data generation failed with exit code $LASTEXITCODE"
    }

    Write-Host ""
    Write-Host "Local raw data generation complete."
    Write-Host "Raw data: .\data\raw"
    Write-Host "Spark ETL still requires a Docker Spark image."
}
finally {
    Pop-Location
}
