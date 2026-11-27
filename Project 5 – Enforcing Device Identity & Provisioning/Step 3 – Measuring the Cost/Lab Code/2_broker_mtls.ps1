# Terminal 2 - mutual TLS broker on port 8884 (the Project 5 posture)
#
# Logs to a file for the same reason as terminal 1: identical logging on both
# brokers, so the only difference between the two ports is the client
# certificate requirement.
$Host.UI.RawUI.WindowTitle = "BROKER-MTLS-8884"
Set-Location -LiteralPath $PSScriptRoot
Write-Host "Mutual TLS broker on 8884 - logging to ..\Screenshots\broker_mtls_8884.log"
Write-Host "Ctrl+C to stop."
& "C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto_mtls_benchmark.conf -v `
    *> "..\Screenshots\broker_mtls_8884.log"
