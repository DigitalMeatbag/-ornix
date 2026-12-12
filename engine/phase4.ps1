param([switch]$Fresh)
$ErrorActionPreference = 'Stop'
$savedVolume = $env:GLYPH_WORK_VOLUME
try {
    if ($Fresh) { $env:GLYPH_WORK_VOLUME = 'glyph-phase4-' + [guid]::NewGuid().ToString('N') }
    if (-not $env:GLYPH_WORK_VOLUME) { $env:GLYPH_WORK_VOLUME = 'glyph-work' }
    New-Item -ItemType Directory -Force out | Out-Null
    $env:GLYPH_WORK_VOLUME | Out-File out/phase4-volume.txt -Encoding utf8
    docker compose -f engine/compose.yaml --profile build run --build --rm builder 2>&1 |
        Tee-Object out/phase4-build.log
    if ($LASTEXITCODE -ne 0) { Write-Error 'Builder failed; see out/phase4-build.log' }
    docker compose -f engine/compose.yaml build kernel
    if ($LASTEXITCODE -ne 0) { Write-Error 'VM image build failed' }
    py engine/native_accept.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Native guest acceptance failed; see out/native-guest.log' }
    py engine/accept.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Purification serial acceptance failed; see out/userspace.log' }
    & ./engine/verify.ps1
    if ($LASTEXITCODE -ne 0) { Write-Error 'Kernel/serial regression failed; see out/smoke.log' }
    Write-Output 'PHASE4_OK'
} finally {
    $env:GLYPH_WORK_VOLUME = $savedVolume
}
