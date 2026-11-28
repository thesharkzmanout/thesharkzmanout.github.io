$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$image = 'HowieOs-2.0-amd64.iso'
$lines = Get-Content 'SHA256SUMS'
$parts = @($lines | ForEach-Object { ($_ -split '  ',2)[1] } | Where-Object { $_ -like "$image.part*" })
if (-not $parts.Count) { throw 'No ISO parts were listed in SHA256SUMS.' }
$target = $image
if (-not (Test-Path -LiteralPath $image)) {
    foreach ($part in $parts) { if (-not (Test-Path -LiteralPath $part)) { throw "Missing $part" } }
    $destination = [IO.File]::Create("$PSScriptRoot/$image.partial")
    try {
        foreach ($part in $parts) {
            $inputFile = [IO.File]::OpenRead("$PSScriptRoot/$part")
            try { $inputFile.CopyTo($destination) } finally { $inputFile.Dispose() }
        }
    } finally { $destination.Dispose() }
    $target = "$image.partial"
}
$expectedLine = $lines | Where-Object { ($_ -split '  ',2)[1] -eq $image } | Select-Object -First 1
if (-not $expectedLine) { throw 'The image checksum is missing.' }
$expected = ($expectedLine -split '  ',2)[0]
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $target).Hash.ToLower()
if ($actual -ne $expected) { throw 'Checksum mismatch. Download the parts again.' }
if ($target -ne $image) { Move-Item $target $image }
Write-Host "Verified $image. It is ready for your USB image writer."
