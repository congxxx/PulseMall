$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $ProjectRoot

function Assert-PathExists {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [string]$Label
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Missing ${Label}: $Path"
    }
    Write-Host "OK: $Label"
}

function Assert-GlobExists {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [string]$Filter,

        [Parameter(Mandatory = $true)]
        [string]$Label
    )

    $Match = Get-ChildItem -LiteralPath $Path -Filter $Filter -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $Match) {
        throw "Missing ${Label}: $Path\$Filter"
    }
    Write-Host "OK: $Label"
}

try {
    Assert-PathExists ".\reports\data_quality.md" "data quality report"
    Assert-GlobExists ".\reports\ads_daily_overview" "part-*.csv" "ADS daily overview CSV"
    Assert-GlobExists ".\reports\ads_top_skus" "part-*.csv" "ADS top SKUs CSV"
    Assert-GlobExists ".\reports\ads_channel_funnel" "part-*.csv" "ADS channel funnel CSV"

    foreach ($Layer in @("ods", "dwd", "dws", "ads")) {
        Assert-PathExists ".\warehouse\$Layer" "warehouse $Layer layer"
        $Parquet = Get-ChildItem -LiteralPath ".\warehouse\$Layer" -Recurse -Filter "*.parquet" -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $Parquet) {
            throw "Missing parquet output in warehouse layer: $Layer"
        }
        Write-Host "OK: warehouse $Layer parquet output"
    }

    $QualityContent = Get-Content -Encoding UTF8 -LiteralPath ".\reports\data_quality.md" -Raw
    if ($QualityContent -match "\| [^|]+ \| 失败 \|") {
        throw "Data quality report contains failed checks."
    }

    Write-Host ""
    Write-Host "All PulseMall pipeline acceptance checks passed."
}
finally {
    Pop-Location
}
