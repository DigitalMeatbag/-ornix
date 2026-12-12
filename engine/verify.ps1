if ($env:GLYPH_ACCEPT_IMAGE) {
    $bootOutput = docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges:true -e MEMORY=1024M -e KERNEL_APPEND=glyph.smoke=1 $env:GLYPH_ACCEPT_IMAGE 2>&1
} else {
    $bootOutput = docker compose -f engine/compose.yaml run --rm -T -e KERNEL_APPEND=glyph.smoke=1 kernel 2>&1
}
$bootStatus = $LASTEXITCODE
$bootText = (($bootOutput | ForEach-Object { "$_" }) -join "`n").Replace("`r", '')
$smokeLog = if ($env:GLYPH_ACCEPT_IMAGE) { 'out/phase5/smoke.log' } else { 'out/smoke.log' }
$bootText | Out-File $smokeLog -Encoding utf8
if ($bootStatus -ne 0 -or -not $bootText.Contains('GLYPH_BOOT_OK') -or -not $bootText.Contains('GLYPH_TESTS_OK')) {
    $bootOutput
    exit 1
}
if (-not $bootText.Contains("UART_POLICY_BEGIN`nþ`nUART_POLICY_END")) {
    $bootOutput
    Write-Output 'Serial-driver policy check failed'
    exit 1
}
foreach ($codes in @(@(116, 104), @(84, 104), @(84, 72))) {
    $probe = -join ([char[]]$codes)
    if ($bootText.Contains($probe)) {
        $bootOutput
        Write-Output 'Noncanonical guest output'
        exit 1
    }
}
Write-Output 'Guest enforcement checks: PASS'
