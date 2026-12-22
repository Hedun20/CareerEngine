param([switch]$Configure)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$client = Join-Path $PSScriptRoot 'private\tunnel-client.exe'
$venv = Join-Path $PSScriptRoot 'private\mcp-venv'
$python = Join-Path $venv 'Scripts\python.exe'
$server = Join-Path $PSScriptRoot 'mcp_server.py'
$profile = 'careerengine-local'
if (!(Test-Path $client)) {
    throw 'Download the official Windows tunnel-client and extract tunnel-client.exe into private first.'
}
if (!(Test-Path $python)) {
    python -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
}
& $python -c 'from mcp.server.fastmcp import FastMCP'
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install -r requirements-mcp.txt
    if ($LASTEXITCODE -ne 0) { throw 'MCP dependency installation failed.' }
}
$secureKey = Read-Host 'Restricted tunnel runtime key (input hidden)' -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
try {
    $env:CONTROL_PLANE_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    $secureKey.Dispose()
}
try {
    if ($Configure) {
        $tunnel = Read-Host 'Tunnel ID'
        if ($tunnel -notmatch '^tunnel_[a-zA-Z0-9_-]+$') { throw 'Invalid tunnel ID.' }
        $command = '"' + $python + '" "' + $server + '"'
        & $client init --sample sample_mcp_stdio_local --profile $profile --tunnel-id $tunnel --mcp-command $command
        if ($LASTEXITCODE -ne 0) { throw 'Tunnel profile configuration failed.' }
    }
    & $client doctor --profile $profile --explain
    if ($LASTEXITCODE -ne 0) { throw 'Tunnel diagnostics failed. Check permissions and workspace association.' }
    & $client run --profile $profile --admin-ui.enabled
    if ($LASTEXITCODE -ne 0) { throw 'Tunnel stopped with an error.' }
} finally {
    Remove-Item Env:CONTROL_PLANE_API_KEY -ErrorAction SilentlyContinue
}
