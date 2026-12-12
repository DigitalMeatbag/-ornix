$bootOutput = docker compose -f engine/compose.yaml run --rm -T -e KERNEL_APPEND=glyph.smoke=1 kernel 2>&1
$bootStatus = $LASTEXITCODE
$bootText = (($bootOutput | ForEach-Object { "$_" }) -join "`n").Replace("`r", '')
$bootText | Out-File out/smoke.log -Encoding utf8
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
