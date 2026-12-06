cd ~/handover/h45
M=${1:-scratch}; X=${2:-s}; P="python3 scen45.py $M"
$P A cfo loop45-$X-a "I spent 250 on test-gift-fund today, log it."
$P B clo loop45-$X-b "Log a purchase of 120 for test-orchids."
$P C cho loop45-$X-c "Log that the test-stretching class cost 300."
$P D cfo loop45-$X-d "I spent 40 USD on test-gift-fund."
$P E coo loop45-$X-e "@COO tell the CFO I spent 75 on test-snack."
$P F cos loop45-$X-f "Add a calendar entry for test-pay-bill on 2027-01-26 at 9 am for one hour, about 500."
