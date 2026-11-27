# Terminal 2 - the four identity attack scenarios from Maya's testing guide
#
# Each scenario is run on its own so the output of each can be captured
# separately, then "--mode all" produces the combined summary table.
$Host.UI.RawUI.WindowTitle = "IDENTITY-TESTS"
Set-Location -LiteralPath $PSScriptRoot
$env:PATH = "C:\Users\chike\anaconda3;C:\Users\chike\anaconda3\Scripts;C:\Users\chike\anaconda3\Library\bin;" + $env:PATH

python identity_tester.py --mode test-correct   | Tee-Object -FilePath "..\Screenshots\scenario_a_correct_cert.log"
python identity_tester.py --mode test-no-cert   | Tee-Object -FilePath "..\Screenshots\scenario_b_no_cert.log"
python identity_tester.py --mode test-wrong-ca  | Tee-Object -FilePath "..\Screenshots\scenario_c_wrong_ca.log"
python identity_tester.py --mode test-expired   | Tee-Object -FilePath "..\Screenshots\scenario_d_expired.log"
python identity_tester.py --mode all            | Tee-Object -FilePath "..\Screenshots\all_scenarios.log"
