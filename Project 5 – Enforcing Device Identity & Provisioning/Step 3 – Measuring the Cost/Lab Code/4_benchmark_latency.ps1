# Terminal 4 - message-latency benchmark, 50 measured messages through each broker
#
# --warmup 10 discards the first 10 messages per side; both orders run for the
# same reason as the connection benchmark.
$Host.UI.RawUI.WindowTitle = "BENCH-LATENCY"
Set-Location -LiteralPath $PSScriptRoot
$env:PATH = "C:\Users\chike\anaconda3;C:\Users\chike\anaconda3\Scripts;C:\Users\chike\anaconda3\Library\bin;" + $env:PATH
python mtls_benchmark.py --mode latency --count 50 --warmup 10 --order tls-first  | Tee-Object -FilePath "..\Screenshots\latency_benchmark_tls_first.log"
python mtls_benchmark.py --mode latency --count 50 --warmup 10 --order mtls-first | Tee-Object -FilePath "..\Screenshots\latency_benchmark_mtls_first.log"
