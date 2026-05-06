$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SparkImage = if ($env:SPARK_IMAGE) { $env:SPARK_IMAGE } else { "spark:3.5.8-python3" }
Push-Location $ProjectRoot

function Invoke-DockerStep {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Message,

        [Parameter(Mandatory = $true)]
        [scriptblock]$Command
    )

    Write-Host $Message
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Message failed with exit code $LASTEXITCODE"
    }
}

function Invoke-NativeCommand {
    param(
        [Parameter(Mandatory = $true)]
        [scriptblock]$Command
    )

    $PreviousPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $Command
        return $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $PreviousPreference
    }
}

function Assert-DockerImage {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Image
    )

    Write-Host "Checking Docker image: $Image"
    $InspectExitCode = Invoke-NativeCommand {
        docker image inspect $Image *> $null
    }
    if ($InspectExitCode -eq 0) {
        Write-Host "Docker image already exists locally: $Image"
        return
    }

    Write-Host "Docker image is not local. Pulling: $Image"
    $PullExitCode = Invoke-NativeCommand {
        docker pull $Image
    }
    if ($PullExitCode -ne 0) {
        Write-Host ""
        Write-Host "Docker image pull failed: $Image"
        Write-Host "Your Docker output shows requests going through a registry mirror such as docker.xuanyuan.me."
        Write-Host "That mirror is returning 429 Too Many Requests, so Docker cannot download Spark."
        Write-Host "If Docker reports access denied for //./pipe/docker_engine, run this script from a PowerShell session with Docker access."
        Write-Host ""
        Write-Host "Fix options:"
        Write-Host "1. Open Docker Desktop -> Settings -> Docker Engine."
        Write-Host "2. Remove or replace the failing registry-mirrors entry."
        Write-Host "3. Click Apply & Restart."
        Write-Host "4. Retry: docker pull $Image"
        Write-Host ""
        Write-Host "If you already have another Spark Python image locally, run:"
        Write-Host '$env:SPARK_IMAGE="your-local-spark-image:tag"'
        Write-Host 'powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1'
        throw "Unable to pull Docker image: $Image"
    }
}

try {
    Invoke-DockerStep "Validating Docker Compose configuration..." {
        docker compose config --quiet
    }

    Assert-DockerImage $SparkImage

    Invoke-DockerStep "Generating raw mall data..." {
        docker compose run --rm data-seed
    }

    Invoke-DockerStep "Running Spark warehouse ETL..." {
        docker compose run --rm spark-etl
    }

    Invoke-DockerStep "Running data quality checks..." {
        docker compose run --rm quality-check
    }

    Write-Host ""
    Write-Host "Pipeline complete."
    Write-Host "Reports: $ProjectRoot\reports"
    Write-Host "Warehouse: $ProjectRoot\warehouse"
}
finally {
    Write-Host "Cleaning Docker services..."
    docker compose down
    Pop-Location
}
