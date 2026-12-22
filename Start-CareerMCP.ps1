param([switch]$Configure, [switch]$ForgetKey)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$private = Join-Path $PSScriptRoot 'private'
$client = Join-Path $private 'mcp-tools\tunnel-client.exe'
$venv = Join-Path $private 'mcp-venv'
$python = Join-Path $venv 'Scripts\python.exe'
$server = Join-Path $PSScriptRoot 'mcp_server.py'
$profile = 'careerengine-local'
$marker = Join-Path $private 'mcp-profile-configured.txt'
$keyFile = Join-Path $private 'mcp-runtime-key.dpapi'
if ($ForgetKey) {
    if (Test-Path $keyFile) { Remove-Item -LiteralPath $keyFile }
    Write-Host 'Saved MCP runtime key removed.'
    exit 0
}

python install_tunnel_client.py
if ($LASTEXITCODE -ne 0) { throw 'Official tunnel-client installation failed.' }
if (!(Test-Path $python)) {
    python -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
}
& $python -c 'from mcp.server.fastmcp import FastMCP'
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install -r requirements-mcp.txt
    if ($LASTEXITCODE -ne 0) { throw 'MCP dependency installation failed.' }
}

$secureKey = $null
$remember = $false
if (Test-Path $keyFile) {
    try {
        $secureKey = (Get-Content -LiteralPath $keyFile -Raw).Trim() | ConvertTo-SecureString
    } catch {
        Write-Warning 'Saved key could not be decrypted. Enter it again.'
    }
}
if ($null -eq $secureKey) {
    $secureKey = Read-Host 'Restricted tunnel runtime key (input hidden)' -AsSecureString
    $remember = (Read-Host 'Save encrypted key for this Windows user? [y/N]') -eq 'y'
}
$previousKey = $env:CONTROL_PLANE_API_KEY
try {
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
    try {
        $env:CONTROL_PLANE_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    }
    if ($Configure -or !(Test-Path $marker)) {
        $tunnel = Read-Host 'Tunnel ID'
        if ($tunnel -notmatch '^tunnel_[a-zA-Z0-9_-]+$') { throw 'Invalid tunnel ID.' }
        $command = '"' + $python + '" "' + $server + '"'
        & $client init --sample sample_mcp_stdio_local --profile $profile --tunnel-id $tunnel --mcp-command $command
        if ($LASTEXITCODE -ne 0) { throw 'Tunnel profile configuration failed.' }
        Set-Content -LiteralPath $marker -Value $tunnel -Encoding Ascii
    }
    & $client doctor --profile $profile --explain
    if ($LASTEXITCODE -ne 0) { throw 'Tunnel diagnostics failed. Check permissions and workspace association.' }
    if ($remember) {
        $secureKey | ConvertFrom-SecureString | Set-Content -LiteralPath $keyFile -Encoding Ascii
    }
    & $client run --profile $profile --admin-ui.enabled
    if ($LASTEXITCODE -ne 0) { throw 'Tunnel stopped with an error.' }
} finally {
    if ($null -eq $previousKey) {
        Remove-Item Env:CONTROL_PLANE_API_KEY -ErrorAction SilentlyContinue
    } else {
        $env:CONTROL_PLANE_API_KEY = $previousKey
    }
    $secureKey.Dispose()
}
