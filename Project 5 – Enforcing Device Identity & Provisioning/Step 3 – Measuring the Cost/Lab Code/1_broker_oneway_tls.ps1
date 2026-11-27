# Terminal 1 - one-way TLS broker on port 8883 (the Project 4 baseline)
#
# -v output goes to a FILE, not this window. A broker writing verbose logs to a
# visible console blocks on every write, which added ~20 ms to each connection
# and made whichever broker had a console window look far slower than the other.
# Both brokers must log the same way or the benchmark measures the console, not
# the handshake.
$Host.UI.RawUI.WindowTitle = "BROKER-ONEWAY-8883"
Set-Location -LiteralPath $PSScriptRoot
Write-Host "One-way TLS broker on 8883 - logging to ..\Screenshots\broker_oneway_tls_8883.log"
Write-Host "Ctrl+C to stop."
& "C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto_tls.conf -v `
    *> "..\Screenshots\broker_oneway_tls_8883.log"
