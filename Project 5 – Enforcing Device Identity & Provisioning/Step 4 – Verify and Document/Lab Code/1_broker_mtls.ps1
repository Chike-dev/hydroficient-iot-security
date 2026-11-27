# Terminal 1 - mutual TLS broker on port 8883, the target for the attack simulations
#
# Logs to a file rather than the console: a console-attached broker blocks on
# every log line (see the Step 3 lab log), and here the broker-side rejection
# messages are the evidence, so they need to land in a file we can keep.
$Host.UI.RawUI.WindowTitle = "BROKER-MTLS-8883"
Set-Location -LiteralPath $PSScriptRoot
Write-Host "Mutual TLS broker on 8883 - logging to ..\Screenshots\broker_mtls_8883.log"
Write-Host "Ctrl+C to stop."
& "C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto_mtls.conf -v `
    *> "..\Screenshots\broker_mtls_8883.log"
