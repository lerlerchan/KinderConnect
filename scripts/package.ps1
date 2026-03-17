Param(
    [string]$Output = "dist\kinderconnect-mvp.zip"
)

$ErrorActionPreference = "Stop"

$staging = "dist\package-staging"
if (Test-Path $staging) {
    Remove-Item -Recurse -Force $staging
}
New-Item -ItemType Directory -Path $staging | Out-Null

$includePaths = @("app", "static", "tests", "scripts", "requirements.txt", "README.md", "CLAUDE.md")
foreach ($path in $includePaths) {
    if (Test-Path $path) {
        Copy-Item -Path $path -Destination $staging -Recurse -Force
    }
}

$outputDir = Split-Path -Parent $Output
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

if (Test-Path $Output) {
    Remove-Item -Force $Output
}

Compress-Archive -Path "$staging\*" -DestinationPath $Output -Force
Remove-Item -Recurse -Force $staging
Write-Host "Package created at $Output"
