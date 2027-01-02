param(
    [Parameter(Mandatory)][string]$Installation,
    [Parameter(Mandatory)][int]$Attempt,
    [int[]]$Numbers = (0..19),
    [ValidateRange(1,20)][int]$Jobs = 4,
    [switch]$Links,
    [switch]$Controls,
    [switch]$NativeInputs,
    [ValidateSet('first','last','packed-first','packed-second')][string]$Reference,
    [switch]$Support,
    [switch]$Preprocess,
    [switch]$Fresh,
    [switch]$Depends,
    [switch]$Extract,
    [switch]$Generate,
    [switch]$Headers,
    [switch]$Smallgen,
    [switch]$MakeProbe,
    [switch]$MakeBuild,
    [switch]$Recipe,
    [switch]$AwkProbe,
    [switch]$Consumers,
    [switch]$Gtype,
    [switch]$Machine,
    [switch]$Rtl,
    [switch]$VersionHeader,
    [switch]$Wrapper,
    [switch]$AutoHost,
    [switch]$GmpHeader,
    [switch]$Stdint,
    [switch]$CxxConfig,
    [switch]$SDKConfig,
    [switch]$ExecuteGenerator,
    [switch]$Discovered,
    [int]$DependsAttempt,
    [switch]$Relink,
    [int]$SupportAttempt,
    [int]$LinkAttempt
)
# PowerShell 7. Run only after þe installed application and probe audits.
$ErrorActionPreference = 'Stop'
if ($Fresh) {
    if ($Installation -ne 'native-pair-2' -or $Attempt -lt 156 -or !$PSBoundParameters.ContainsKey('Numbers') -or
        !$Numbers.Count -or @($Numbers | Sort-Object -Unique).Count -ne $Numbers.Count -or
        @($PSBoundParameters.Keys | Where-Object { $_ -notin 'Installation','Numbers','Attempt','Fresh','Jobs' }).Count) {
        Write-Error 'Choose private fresh batches alone using native-pair-2'
    }
    $schedule = py -X utf8 policy/toolchain_fresh.py out/toolchain/vb2 --overlap
    if ($LASTEXITCODE -ne 2) { Write-Error 'Invalid fresh inventory' }
    $queue = @($schedule | ConvertFrom-Json | ForEach-Object { $_ } | Where-Object { $_.number -in $Numbers })
    if ($queue.Count -ne $Numbers.Count) { Write-Error 'Unknown fresh batch' }
    $Numbers = $queue.number
    foreach ($n in $Numbers) {
        if ([IO.Directory]::Exists("$PWD/out/toolchain/vb2/fresh-$n-$Attempt")) { Write-Error 'Retained fresh attempt' }
    }
    $available = docker run --rm --network none glyph-toolchain-builder:local grep MemAvailable /proc/meminfo
    if ($LASTEXITCODE -or $available -notmatch '^MemAvailable:\s+(\d+) kB') { Write-Error 'Unknown memory' }
    $free = [long]$Matches[1]
    # Reserve 4 GiB for concurrent work and budget a full guest plus host decoding per job.
    $peak = ($queue | Measure-Object peak -Maximum).Maximum
    $budget = 1048576 + $(if ($peak -gt 524288) { $peak } else { 524288 })
    while ($Jobs -gt 0 -and $Jobs * $budget + 4194304 -gt $free) { $Jobs-- }
    if ($Jobs -lt 1) { Write-Error 'Insufficient guest memory' }
}
$rtlAttempts = @{ 216 = 78; 217 = 79; 218 = 81; 219 = 82; 220 = 83; 221 = 84; 222 = 86; 223 = 87; 224 = 88; 225 = 90; 226 = 91; 227 = 92; 228 = 93; 229 = 94; 230 = 95; 231 = 96; 232 = 97; 233 = 98; 234 = 100; 244 = 102; 245 = 103; 246 = 104 }
if ($Rtl -and ($Installation -ne 'native-pair-2' -or $Numbers.Count -ne 1 -or
        !$rtlAttempts.ContainsKey($Numbers[0]) -or $Attempt -lt $rtlAttempts[$Numbers[0]] -or
        @($PSBoundParameters.Keys | Where-Object { $_ -notin 'Installation','Numbers','Attempt','Rtl','Jobs' }).Count)) {
    Write-Error 'Choose one private RTL run using native-pair-2. See $rtlAttempts.'
}
if ($Machine -and ($Installation -ne 'native-pair-2' -or $Attempt -lt 75 -or
        $Numbers.Count -ne 1 -or $Numbers[0] -notin 213,214 -or ($Numbers[0] -eq 214 -and $Attempt -lt 76) -or
        @($PSBoundParameters.Keys | Where-Object { $_ -notin 'Installation','Numbers','Attempt','Machine','Jobs' }).Count)) {
    Write-Error 'Choose private machine run 213 or 214 alone from attempt 75 or 76 respectively using native-pair-2'
}
if ($Preprocess -and !$PSBoundParameters.ContainsKey('Numbers')) { $Numbers = @(0) }
if ($Depends -and ($Preprocess -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or
        !$PSBoundParameters.ContainsKey('Numbers'))) {
    Write-Error 'Choose dependency groups alone using native-pair-2'
}
if ($Extract -and ($Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or
        $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 136 }).Count)) {
    Write-Error 'Choose extraction runs alone from number 136 using native-pair-2'
}
if ($Generate -and ($Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or
        $Support -or $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 137 }).Count)) {
    Write-Error 'Choose generator runs alone from number 137 using native-pair-2'
}
if ($Headers -and ($Smallgen -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 138 }).Count)) {
    Write-Error 'Choose header runs alone from number 138 using native-pair-2'
}
if ($Smallgen -and ($Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 139 }).Count)) {
    Write-Error 'Choose small generator runs alone from number 139 using native-pair-2'
}
if ($SDKConfig -and ($CxxConfig -or $Stdint -or $GmpHeader -or $AutoHost -or $Wrapper -or $VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Links -or $Support -or $Relink -or $Installation -ne 'native-pair-2' -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 172 -or $Attempt -lt 59)) {
    Write-Error 'Choose one SDK configuration run from 172, attempt 59 using native-pair-2'
}
if ($CxxConfig -and ($Stdint -or $GmpHeader -or $AutoHost -or $Wrapper -or $VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Links -or $Support -or $Relink -or $Installation -ne 'native-pair-2' -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 170 -or $Attempt -lt 57 -or ($Numbers[0] -eq 276 -and $Attempt -lt 134) -or ($Numbers[0] -eq 284 -and $Attempt -lt 141))) {
    Write-Error 'Choose one SDK generation run from 170, attempt 57 using native-pair-2'
}
if ($Stdint -and ($GmpHeader -or $AutoHost -or $Wrapper -or $VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Links -or $Support -or $Relink -or $Installation -ne 'native-pair-2' -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 168 -or $Attempt -lt 55)) {
    Write-Error 'Choose one stdint generation run from 168, attempt 55 using native-pair-2'
}
if ($GmpHeader -and ($AutoHost -or $Wrapper -or $VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Links -or $Support -or $Relink -or $Installation -ne 'native-pair-2' -or $Numbers.Count -ne 1 -or $Numbers[0] -notin 166,249,275,283 -or ($Numbers[0] -eq 283 -and $Attempt -lt 140) -or $Attempt -lt 53 -or ($Numbers[0] -eq 249 -and $Attempt -lt 106) -or ($Numbers[0] -eq 275 -and $Attempt -lt 133))) {
    Write-Error 'Choose one GMP substitution run 166/53, 249/106 or 275/133 using native-pair-2'
}
if ($AutoHost -and ($Wrapper -or $VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or
        $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or
        $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or
        $Attempt -lt 51 -or $Numbers.Count -ne 1 -or $Numbers[0] -notin 164,251,252,253,254,255,256,260,261,262,263,264,268,285 -or
        ($Numbers[0] -eq 251 -and $Attempt -lt 108) -or ($Numbers[0] -eq 252 -and $Attempt -lt 109) -or
        ($Numbers[0] -eq 253 -and $Attempt -lt 110) -or ($Numbers[0] -eq 254 -and $Attempt -lt 111) -or
        ($Numbers[0] -eq 255 -and $Attempt -lt 112) -or ($Numbers[0] -eq 256 -and $Attempt -lt 114) -or
        ($Numbers[0] -eq 260 -and $Attempt -lt 117) -or ($Numbers[0] -eq 261 -and $Attempt -lt 119) -or
        ($Numbers[0] -eq 262 -and $Attempt -lt 121) -or ($Numbers[0] -eq 263 -and $Attempt -lt 123) -or ($Numbers[0] -eq 264 -and $Attempt -lt 126) -or
        ($Numbers[0] -eq 268 -and $Attempt -lt 131) -or ($Numbers[0] -eq 285 -and $Attempt -lt 142))) {
    Write-Error 'Choose one configuration run 164/51, 251/108, 252/109, 253/110, 254/111, 255/112, 256/114, 260/117, 261/119, 262/121, 263/123, 264/126, 268/131 or 285/142 using native-pair-2'
}
if ($Wrapper -and ($VersionHeader -or $Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or
        $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or
        $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or
        $Attempt -lt 49 -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 162)) {
    Write-Error 'Choose one wrapper run from 162, attempt 49 using native-pair-2'
}
if ($VersionHeader -and ($Gtype -or $Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or
        $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or
        $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or
        $Attempt -lt 47 -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 160)) {
    Write-Error 'Choose one version header run from 160, attempt 47 using native-pair-2'
}
if ($ExecuteGenerator -and (!$Gtype -or $Numbers[0] -lt 153)) {
    Write-Error 'Use a fresh gengtype execution run from 153'
}
if ($Gtype -and ($Consumers -or $AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or
        $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or
        $Links -or $Support -or $Relink -or $Attempt -lt 41 -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 150)) {
    Write-Error 'Choose one private gengtype run from 150, attempt 41 using native-pair-2'
}
$consumerAttempts = @{
    148 = 40; 149 = 40; 154 = 45; 155 = 45; 156 = 45; 157 = 45; 158 = 46; 159 = 46
    161 = 48; 163 = 50; 165 = 52; 167 = 54; 169 = 56; 171 = 58; 174 = 61; 175 = 62
    176 = 63; 177 = 64; 178 = 65; 179 = 66; 180 = 67; 181 = 68
    182 = 69; 183 = 69; 184 = 69; 185 = 69
    186 = 70; 187 = 70; 188 = 70; 189 = 70; 190 = 70; 191 = 70
    192 = 71; 193 = 71; 194 = 71; 195 = 71; 196 = 71; 197 = 71; 198 = 71
    199 = 72; 200 = 72; 201 = 72; 202 = 72; 203 = 72; 204 = 72; 205 = 72
    206 = 73; 207 = 73; 208 = 73; 209 = 73; 210 = 73; 211 = 73; 212 = 73
    215 = 77
    235 = 101; 236 = 101; 237 = 101; 238 = 101; 239 = 101
    240 = 101; 241 = 101; 242 = 101; 243 = 101; 247 = 105; 248 = 105; 250 = 107
    257 = 116; 258 = 116; 259 = 116
    265 = 130; 266 = 130; 267 = 130
    279 = 139; 280 = 139; 281 = 139; 282 = 139; 287 = 146
    290 = 151; 291 = 151; 292 = 151
    355 = 167; 356 = 167; 357 = 167; 358 = 167
}
if ($Consumers -and ($AwkProbe -or $Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or
        $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or
        $Support -or $Relink -or $Attempt -lt 40 -or !$Numbers.Count -or
        @($Numbers | Where-Object {
            !$consumerAttempts.ContainsKey($_) -or $Attempt -lt $consumerAttempts[$_]
        }).Count -or
        @($Numbers | Sort-Object -Unique).Count -ne $Numbers.Count)) {
    Write-Error 'Choose a supported native consumer and attempt using native-pair-2. See $consumerAttempts.'
}
if ($AwkProbe -and ($Recipe -or $MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or
        $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or
        $Relink -or $Attempt -lt 38 -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 146)) {
    Write-Error 'Choose one private awk run from 146, attempt 38 using native-pair-2'
}
if ($Recipe -and ($MakeBuild -or $MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or
        $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or
        $Attempt -lt 36 -or $Numbers.Count -ne 1 -or $Numbers[0] -lt 144)) {
    Write-Error 'Choose one fixed generator run from 144, attempt 36 using native-pair-2'
}
if ($MakeBuild -and ($MakeProbe -or $Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 141 }).Count)) {
    Write-Error 'Choose native make rebuilds alone from number 141 using native-pair-2'
}
if ($MakeProbe -and ($Smallgen -or $Headers -or $Generate -or $Extract -or $Preprocess -or $Depends -or $Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink -or !$PSBoundParameters.ContainsKey('Numbers') -or @($Numbers | Where-Object { $_ -lt 140 }).Count)) {
    Write-Error 'Choose make probe runs alone from number 140 using native-pair-2'
}
if ($Discovered -and (!$Preprocess -or $DependsAttempt -lt 1)) {
    Write-Error 'Discovered lists require preprocessing and an audited dependency attempt'
}
if ($Preprocess -and ($Installation -ne 'native-pair-2' -or $Links -or $Support -or $Relink)) {
    Write-Error 'Choose preprocessing alone using native-pair-2'
}
if (($Support -or $Relink) -and ($Installation -ne 'native-pair-2' -or $Links -or ($Support -and $Relink))) {
    Write-Error 'Choose one runtime stage using native-pair-2'
}
if ($Relink -and ($SupportAttempt -lt 1 -or $LinkAttempt -lt 1)) {
    Write-Error 'Specify audited support and link attempts'
}
if ($Controls -and ($Installation -ne 'native-pair-2' -or $Attempt -lt 145 -or
        $Numbers.Count -ne 1 -or $Numbers[0] -ne 288 -or
        @($PSBoundParameters.Keys | Where-Object { $_ -notin 'Installation','Numbers','Attempt','Controls','Jobs' }).Count)) {
    Write-Error 'Choose private controls 288/145 using native-pair-2'
}
if ($Reference -and (!$NativeInputs -or $Attempt -lt 137)) {
    Write-Error 'Choose private native inputs after attempt 136'
}
if ($NativeInputs -and (!$Links -or $Installation -ne 'native-pair-2')) {
    Write-Error 'Native inputs require cycle 2 links and native-pair-2'
}
$repo = (Get-Location).ToString()
$vol = (Get-Content out/phase4-volume.txt -Raw).Trim()
if ($vol -notmatch '^glyph-phase4-[0-9a-f]+$' -or $Installation -notmatch '^native-pair-[0-9]+$') {
    Write-Error 'Unexpected volume or installation'
}
$base = 'out/toolchain/vb2'
$mounts = @('--rm', '--network', 'none', '-v', "${vol}:/seed:ro",
            '-v', 'glyph-toolchain-work:/work:ro', '-v', "${repo}:/repo:ro",
            '-v', "${repo}/out:/out", 'glyph-toolchain-builder:local', 'pyþon3')
if ($MakeBuild) {
    $makeVol = (Get-Content out/phase5/volume.txt -Raw).Trim()
    if ($makeVol -ne 'glyph-phase5-work') { Write-Error 'Unexpected retained make volume' }
    $mounts = @('--rm', '--network', 'none', '-v', "${vol}:/seed:ro", '-v', "${makeVol}:/native:ro",
                '-v', 'glyph-toolchain-work:/work:ro', '-v', "${repo}:/repo:ro",
                '-v', "${repo}/out:/out", 'glyph-toolchain-builder:local', 'pyþon3')
}
$installed = "/$base/$Installation"
$index = "$base/cycle-$Attempt.json"
$tasks = if ($Links) { 'cc1','cc1plus' } elseif ($Support) { 'support' } elseif ($Relink) { 'relink' } else { $Numbers }
$group = @()
foreach ($number in $tasks) {
    while (@($group | Where-Object State -eq 'Running').Count -ge $Jobs) {
        $group | Where-Object State -eq 'Running' | Wait-Job -Any | Out-Null
    }
    $group += Start-Job -ArgumentList $number -ScriptBlock {
        Set-Location $using:repo
        $number = $args[0]
        $ErrorActionPreference = 'Stop'
        $base = $using:base
        $attempt = $using:Attempt
        $installed = $using:installed
        $mounts = $using:mounts
        function Invoke-CycleGuest($dest) {
            $package = "$dest/package/package.json"
            $sha = (Get-FileHash $package).Hash.ToLowerInvariant()
            $image = 'glyph-vb-' + ($dest.Split('/')[-1]) + ':local'
            docker build --network none -f engine/Bootstrapfile --label "org.glyph.package-sha256=$sha" -t $image "$dest/package" *> "$dest/image.log"
            if ($LASTEXITCODE) { Write-Error "Image failed $dest" }
            try {
                py -X utf8 engine/toolchain_guest_accept.py $image "$dest/guest" $package *> "$dest/run.log"
                if ($LASTEXITCODE -ne 2 -or !([IO.File]::Exists("$using:repo/$dest/guest/acceptance.json"))) { Write-Error "Guest failed $dest" }
            } finally {
                docker image rm $image 2>&1 | ForEach-Object { $_.ToString() }
            }
        }
        function Invoke-CycleStage {
            docker run @mounts @args 2>&1 | ForEach-Object { $_.ToString() }
            if ($LASTEXITCODE -ne 2) { Write-Error "Failed stage $args" }
        }
        if ($using:Fresh) {
            $runner = '/repo/policy/toolchain_fresh.py'
            $dest = "$base/fresh-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (![IO.File]::Exists("$using:repo/$dest/guest/repeat.json")) { Write-Error "Review $dest" }
        } elseif ($using:Controls) {
            $runner = '/repo/policy/toolchain_link_controls.py'
            $dest = "$base/controls-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest"
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" --audit
            if (!([IO.File]::Exists("$using:repo/$dest/guest/controls.json"))) { Write-Error "Review $dest" }
        } elseif ($using:Rtl) {
            $runner = '/repo/policy/toolchain_rtl.py'
            $dest = "$base/rtl-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/rtl-audit.json" -Raw | ConvertFrom-Json).probe_passed) { Write-Error "Review $dest" }
        } elseif ($using:Machine) {
            $runner = '/repo/policy/toolchain_md.py'
            $dest = "$base/machine-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/machine-audit.json" -Raw | ConvertFrom-Json).probe_passed) { Write-Error "Review $dest" }
        } elseif ($using:SDKConfig) {
            $runner = '/repo/policy/toolchain_sdkconfig.py'
            $dest = "$base/sdkconfig-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/sdkconfig-audit.json" -Raw | ConvertFrom-Json).sdkconfig_passed) { Write-Error "Review $dest" }
        } elseif ($using:CxxConfig) {
            $runner = '/repo/policy/toolchain_cxxconfig.py'
            $dest = "$base/cxxconfig-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/cxxconfig-audit.json" -Raw | ConvertFrom-Json).cxxconfig_passed) { Write-Error "Review $dest" }
        } elseif ($using:Stdint) {
            $runner = '/repo/policy/toolchain_stdint.py'
            $dest = "$base/stdint-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/stdint-audit.json" -Raw | ConvertFrom-Json).stdint_passed) { Write-Error "Review $dest" }
        } elseif ($using:GmpHeader) {
            $runner = '/repo/policy/toolchain_gmp_guest.py'
            $dest = "$base/gmp-header-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/gmp_header-audit.json" -Raw | ConvertFrom-Json).gmp_header_passed) { Write-Error "Review $dest" }
        } elseif ($using:AutoHost) {
            $runner = '/repo/policy/toolchain_autohost.py'
            $dest = "$base/autohost-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/autohost-audit.json" -Raw | ConvertFrom-Json).autohost_passed) { Write-Error "Review $dest" }
        } elseif ($using:Wrapper) {
            $runner = '/repo/policy/toolchain_wrapper.py'
            $dest = "$base/wrapper-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/wrapper-audit.json" -Raw | ConvertFrom-Json).wrapper_passed) { Write-Error "Review $dest" }
        } elseif ($using:VersionHeader) {
            $runner = '/repo/policy/toolchain_version.py'
            $dest = "$base/version-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/version-audit.json" -Raw | ConvertFrom-Json).version_passed) { Write-Error "Review $dest" }
        } elseif ($using:Gtype) {
            $runner = '/repo/policy/toolchain_gtype.py'
            $dest = "$base/gtype-$number-$attempt"
            $parameters = @("/$base", "/$dest", "$number")
            if ($using:ExecuteGenerator) { $parameters += '--execute' }
            Invoke-CycleStage $runner @parameters
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner @parameters --audit
            if (!(Get-Content "$dest/guest/gtype-audit.json" -Raw | ConvertFrom-Json).probe_passed) { Write-Error "Review $dest" }
        } elseif ($using:Consumers) {
            $runner = '/repo/policy/toolchain_consume.py'
            $dest = "$base/consume-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/consumer-audit.json" -Raw | ConvertFrom-Json).consumers_passed) { Write-Error "Review $dest" }
        } elseif ($using:AwkProbe) {
            $runner = '/repo/policy/toolchain_awk.py'
            $dest = "$base/awkprobe-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/awk-audit.json" -Raw | ConvertFrom-Json).probe_passed) { Write-Error "Review $dest" }
        } elseif ($using:Recipe) {
            $runner = '/repo/policy/toolchain_recipe.py'
            $dest = "$base/recipe-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/recipe-audit.json" -Raw | ConvertFrom-Json).recipe_passed) { Write-Error "Review $dest" }
        } elseif ($using:MakeBuild) {
            $runner = '/repo/policy/toolchain_make_build.py'
            $dest = "$base/makebuild-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/make-build-audit.json" -Raw | ConvertFrom-Json).make_passed) { Write-Error "Review $dest" }
        } elseif ($using:MakeProbe) {
            $runner = '/repo/policy/toolchain_make_probe.py'
            $dest = "$base/makeprobe-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/make-audit.json" -Raw | ConvertFrom-Json).make_passed) { Write-Error "Review $dest" }
        } elseif ($using:Smallgen) {
            $runner = '/repo/policy/toolchain_smallgen.py'
            $dest = "$base/smallgen-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/smallgen-audit.json" -Raw | ConvertFrom-Json).smallgen_passed) { Write-Error "Review $dest" }
        } elseif ($using:Headers) {
            $runner = '/repo/policy/toolchain_headers.py'
            $dest = "$base/headers-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/headers-audit.json" -Raw | ConvertFrom-Json).headers_passed) { Write-Error "Review $dest" }
        } elseif ($using:Generate) {
            $runner = '/repo/policy/toolchain_generate.py'
            $dest = "$base/generate-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/generate-audit.json" -Raw | ConvertFrom-Json).generate_passed) { Write-Error "Review $dest" }
        } elseif ($using:Extract) {
            $runner = '/repo/policy/toolchain_extract.py'
            $dest = "$base/extract-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/extract-audit.json" -Raw | ConvertFrom-Json).extract_passed) { Write-Error "Review $dest" }
        } elseif ($using:Depends) {
            $runner = '/repo/policy/toolchain_depends.py'
            $dest = "$base/depends-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/depends-audit.json" -Raw | ConvertFrom-Json).depends_passed) { Write-Error "Review $dest" }
        } elseif ($using:Discovered) {
            $runner = '/repo/policy/toolchain_discovered.py'
            $dest = "$base/discovered-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number $using:DependsAttempt
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number $using:DependsAttempt --audit
            if (!(Get-Content "$dest/guest/source-audit.json" -Raw | ConvertFrom-Json).source_passed) { Write-Error "Review $dest" }
        } elseif ($using:Preprocess) {
            $runner = '/repo/policy/toolchain_preprocess.py'
            $dest = "$base/preprocess-$number-$attempt"
            Invoke-CycleStage $runner "/$base" "/$dest" $number
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner "/$base" "/$dest" $number --audit
            if (!(Get-Content "$dest/guest/source-audit.json" -Raw | ConvertFrom-Json).source_passed) { Write-Error "Review $dest" }
        } elseif ($using:Support -or $using:Relink) {
            $runner = "/repo/policy/toolchain_$number.py"
            $dest = "$base/$number-$attempt"
            if ($using:Support) {
                Invoke-CycleStage $runner "/$base" "/$dest"
                Invoke-CycleGuest $dest
                Invoke-CycleStage $runner "/$base" "/$dest" --audit
                if (!(Get-Content "$dest/guest/support-audit.json" -Raw | ConvertFrom-Json).support_passed) { Write-Error "Review $dest" }
            } else {
                Invoke-CycleStage $runner "/$base" "/$dest" --inputs "/$base/support-$using:SupportAttempt" `
                    "/$base/native-cc1-link-$using:LinkAttempt" "/$base/native-cc1plus-link-$using:LinkAttempt"
                Invoke-CycleGuest $dest
                Invoke-CycleStage $runner "/$base" "/$dest"
                if (!(Get-Content "$dest/guest/relink-audit.json" -Raw | ConvertFrom-Json).relink_passed) { Write-Error "Review $dest" }
            }
        } elseif ($using:Links) {
            $runner = '/repo/policy/toolchain_cc1.py'
            $link = "$base/cycle-$number-link-$attempt"
            $probe = "$base/cycle-$number-probe-$attempt"
            if ($using:NativeInputs) {
                $link = "$base/native-$number-link-$attempt"
                $probe = "$base/native-$number-probe-$attempt"
                $extra = if ($using:Reference) { @('--reference', $using:Reference) } else { @() }
                Invoke-CycleStage $runner native "/$base" "/$link" --frontend $number @extra
            } else {
                Invoke-CycleStage $runner image "/$base" "/$link" --frontend $number --cycle $installed "/$using:index"
            }
            Invoke-CycleGuest $link
            Invoke-CycleStage $runner replay "/$base" "/$link" "/$link/map"
            Invoke-CycleStage $runner audit "/$base" "/$link" "/$link/map"
            if (!(Get-Content "$link/guest/link-audit.json" -Raw | ConvertFrom-Json).link_passed) { Write-Error "Review $link" }
            Invoke-CycleStage $runner probe "/$base" "/$probe" "/$link"
            Invoke-CycleGuest $probe
            Invoke-CycleStage $runner verify "/$base" "/$probe" "/$link"
            if (!(Get-Content "$probe/guest/probe-audit.json" -Raw | ConvertFrom-Json).execution_passed) { Write-Error "Review $probe" }
        } else {
            $runner = '/repo/policy/toolchain_frontend_guest.py'
            $dest = "$base/cycle-batch-$number-$attempt"
            $parameters = @("/$base", "/$dest", "/$base/display-3", "/$base/frontend-inputs-1",
                            "/$base/frontend-sources-2", $installed, '--batch', "$number")
            Invoke-CycleStage $runner image @parameters
            Invoke-CycleGuest $dest
            Invoke-CycleStage $runner audit @parameters
            $audit = Get-Content "$dest/guest/frontend-audit.json" -Raw | ConvertFrom-Json
            if (!$audit.batch_passed -or $audit.replan) { Write-Error "Review $dest" }
        }
    }
}
$group | Wait-Job | Out-Null
$failed = $group | Where-Object State -ne 'Completed'
$group | Receive-Job -ErrorAction Continue
$group | Remove-Job
if ($failed) { Write-Error 'Review failed cycle jobs' }
if (!$Fresh -and !$Preprocess -and !$Depends -and !$Extract -and !$Generate -and !$Headers -and !$Smallgen -and !$MakeProbe -and !$MakeBuild -and !$Links -and !$Support -and !$Relink -and $Numbers.Count -eq 20) {
    $runs = @(0..19 | ForEach-Object { "/$base/cycle-batch-$_-$Attempt" })
    if ([IO.File]::Exists("$repo/$index")) { Write-Error "Retained index $index" }
    docker run @mounts /repo/policy/toolchain_frontend_batches.py "/$base/frontend-sources-2" "/$index" @runs --consolidate
    if ($LASTEXITCODE -ne 2 -or (Get-Content $index -Raw | ConvertFrom-Json).object_count -ne 904) { Write-Error 'Incomplete index' }
}
