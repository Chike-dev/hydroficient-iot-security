# Terminal 3 - connection-time benchmark, 20 measured trials against each broker
#
# --warmup 5 discards the first 5 trials per side (cold start); --order runs the
# pair both ways so an order effect cannot be mistaken for the cost of mTLS.
$Host.UI.RawUI.WindowTitle = "BENCH-CONNECTION"
Set-Location -LiteralPath $PSScriptRoot
$env:PATH = "C:\Users\chike\anaconda3;C:\Users\chike\anaconda3\Scripts;C:\Users\chike\anaconda3\Library\bin;" + $env:PATH
python mtls_benchmark.py --mode connection --trials 20 --warmup 5 --order tls-first  | Tee-Object -FilePath "..\Screenshots\connection_benchmark_tls_first.log"
python mtls_benchmark.py --mode connection --trials 20 --warmup 5 --order mtls-first | Tee-Object -FilePath "..\Screenshots\connection_benchmark_mtls_first.log"
