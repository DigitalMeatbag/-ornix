param(
    [switch]$Fresh,
    [switch]$Offline,
    [switch]$ReuseSeed,
    [switch]$VerifyPartial,
    [string]$SeedVolume,
    [string]$WorkVolume = 'glyph-phase5-work'
)
$ErrorActionPreference = 'Stop'
if ($Fresh -and $ReuseSeed) { Write-Error 'Fresh and ReuseSeed conflict' }
if (-not $SeedVolume) { $SeedVolume = (Get-Content out/phase4-volume.txt -Raw).Trim() }
if ($SeedVolume -notmatch '^glyph-(phase4-[0-9a-f]+|work)$') { Write-Error 'Select an engine Phase IV seed volume' }
if ($Fresh) { $WorkVolume = 'glyph-phase5-' + [guid]::NewGuid().ToString('N') }
if ($WorkVolume -eq $SeedVolume -or $WorkVolume -notmatch '^glyph-phase5-') { Write-Error 'Select a separate Phase V work volume' }
$repo = (Get-Location).ToString()
New-Item -ItemType Directory -Force out/phase5 | Out-Null
$WorkVolume | Out-File out/phase5/volume.txt -Encoding utf8
$ids = @(docker ps --filter label=com.docker.compose.service=kernel -q)
if ($LASTEXITCODE -ne 0) { Write-Error 'Cannot inspect original guests' }
function GuestInventory {
    if ($ids.Count) { docker inspect --format '{{.Id}} {{.Name}} {{.State.StartedAt}} {{.RestartCount}}' @ids }
}
$before = @(GuestInventory)
$before | Out-File out/phase5/live-before.txt -Encoding utf8
$mounts = @('--rm', '-v', "${SeedVolume}:/seed:ro", '-v', "${WorkVolume}:/work",
            '-v', "${repo}:/repo:ro", '-v', "${repo}/out:/out")
function SeedStep([string]$Script, [string]$Log, [switch]$Online, [string[]]$ExtraArgs = @()) {
    $network = if ($Online -and -not $Offline) { 'bridge' } else { 'none' }
    docker run @mounts --network $network glyph-builder:local pyþon3 "/repo/$Script" @ExtraArgs 2>&1 | Tee-Object $Log
    if ($LASTEXITCODE -ne 0) { Write-Error "Seed step failed: $Script" }
}
$savedImage = $env:GLYPH_ACCEPT_IMAGE
$savedLog = $env:GLYPH_ACCEPT_LOG
try {
    SeedStep -Script 'policy/check.py' -Log 'out/phase5/source-gate.log'
    if ($ReuseSeed) { SeedStep -Script 'policy/verify.py' -Log 'out/phase5/checks.log' }
    if (-not $ReuseSeed) {
        SeedStep -Script 'policy/bootstrap_sources.py' -Log 'out/phase5/sources.log' -Online
        SeedStep -Script 'policy/bootstrap_kernel.py' -Log 'out/phase5/seed-kernel-build.log'
        SeedStep -Script 'policy/bootstrap.py' -Log 'out/phase5/seed.log' -ExtraArgs @('/seed', '/work/phase5')
        docker build -f engine/Bootstrapfile -t glyph-bootstrap:local out/phase5
        if ($LASTEXITCODE -ne 0) { Write-Error 'Experimental runtime build failed' }
    }
    py engine/bootstrap_accept.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Native bootstrap experiment failed; see out/phase5/guest.log' }
    docker run --rm --network none -v "${repo}:/repo:ro" -v "${repo}/out:/out" glyph-builder:local pyþon3 /repo/policy/bootstrap_audit.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Actual-artifact audit failed' }
    $env:GLYPH_ACCEPT_IMAGE = 'glyph-bootstrap:local'
    $env:GLYPH_ACCEPT_LOG = 'out/phase5/userspace.log'
    py engine/native_accept.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Native application regression failed' }
    py engine/accept.py
    if ($LASTEXITCODE -ne 0) { Write-Error 'Purification regression failed' }
    & ./engine/verify.ps1
    if ($LASTEXITCODE -ne 0) { Write-Error 'Kernel/UART regression failed' }
    $after = @(GuestInventory)
    $after | Out-File out/phase5/live-after.txt -Encoding utf8
    if (($before -join "`n") -ne ($after -join "`n")) { Write-Error 'Original guest identity or restart count changed' }
    git diff --quiet f4ebf23 -- control
    if ($LASTEXITCODE -ne 0) { Write-Error 'Frozen control differs' }
    Write-Output 'PHASE5_PARTIAL_VERIFIED; NO_SUCCESSOR; PHASE_V_INCOMPLETE'
    if (-not $VerifyPartial) { exit 2 }
} finally {
    $env:GLYPH_ACCEPT_IMAGE = $savedImage
    $env:GLYPH_ACCEPT_LOG = $savedLog
}
