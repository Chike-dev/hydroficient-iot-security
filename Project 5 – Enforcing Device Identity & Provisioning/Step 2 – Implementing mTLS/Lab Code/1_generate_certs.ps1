$Host.UI.RawUI.WindowTitle = 'P5 S2 - Certificate Generation'
Set-Location $PSScriptRoot
& 'C:\Users\chike\anaconda3\python.exe' generate_client_certs.py
Write-Host ''
Write-Host '===== certs folder ====='
Get-ChildItem certs | Select-Object -ExpandProperty Name
