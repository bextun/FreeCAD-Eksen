# FreeCAD Eksen for Windows, from PowerShell:   irm https://bextun.github.io/FreeCAD-Eksen/windows.ps1 | iex
# Fetches the setup, checks it and opens it. Everything goes into your own folder; no administrator, and a FreeCAD you already use stays as it is.
& {
    $ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072     # TLS 1.2 for older ones
    $from = if ($env:EKSEN_RELEASE) { $env:EKSEN_RELEASE } else { 'https://github.com/bextun/FreeCAD-Eksen/releases/latest/download' }
    $name = 'FreeCAD-Eksen-Setup.exe'; $file = Join-Path $env:TEMP $name
    Write-Host 'Getting FreeCAD Eksen ...'
    Invoke-WebRequest "$from/$name" -OutFile $file -UseBasicParsing
    $sums = (New-Object Net.WebClient).DownloadString("$from/SHA256SUMS")
    $want = ($sums -split "`n" | Where-Object { $_ -match [regex]::Escape($name) }) -split '\s+' | Select-Object -First 1
    if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $want) { Remove-Item $file; throw 'The download is damaged. Please try again.' }
    Start-Process $file
}
