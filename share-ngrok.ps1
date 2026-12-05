$ErrorActionPreference = 'Stop'

$portableNgrok = Join-Path $PSScriptRoot 'dist\ngrok\ngrok.exe'
if (Test-Path -LiteralPath $portableNgrok) {
    $ngrokExecutable = $portableNgrok
} else {
    $installedNgrok = Get-Command ngrok -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $installedNgrok) {
        throw 'Install ngrok first. See the "Share online with ngrok" section in README.md.'
    }
    $ngrokExecutable = $installedNgrok.Source
}

$configArguments = @()
$localConfig = Join-Path $PSScriptRoot 'instance\ngrok.yml'
if (Test-Path -LiteralPath $localConfig) {
    $configArguments = @('--config', $localConfig)
}

& $ngrokExecutable config check @configArguments
if ($LASTEXITCODE -ne 0) {
    throw 'Configure your ngrok authtoken first using the instructions in README.md.'
}

try {
    $response = Invoke-WebRequest -Uri 'http://127.0.0.1:5000/login' -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -ne 200) {
        throw 'The login page did not return HTTP 200.'
    }
} catch {
    throw 'Start the app with .\start.ps1 in another terminal before sharing it.'
}

Write-Host 'Sharing http://127.0.0.1:5000. Open the HTTPS Forwarding URL printed by ngrok.'
Write-Host 'Keep the app and this terminal running. Press Ctrl+C here to stop sharing.'
& $ngrokExecutable http 'http://127.0.0.1:5000' @configArguments
if ($LASTEXITCODE -ne 0) {
    throw 'ngrok stopped with an error. Review its message above.'
}
