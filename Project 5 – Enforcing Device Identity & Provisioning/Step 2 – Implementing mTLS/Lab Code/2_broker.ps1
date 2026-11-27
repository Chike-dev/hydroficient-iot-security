$Host.UI.RawUI.WindowTitle = 'P5 S2 - mTLS Broker'
Set-Location $PSScriptRoot
& 'C:\Program Files\mosquitto\mosquitto.exe' -c mosquitto_mtls.conf -v
