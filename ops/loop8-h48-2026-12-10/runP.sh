cd ~/handover/h48
M=${1:-scratch}; X=${2:-s}; P="python3 scen48.py $M"
$P A clo loop48-$X-a "I plan to buy a test-brush for about 300 on Friday."
$P B coo loop48-$X-b "@COO I plan to buy a test-leash for 200, put it on the list."
$P C clo loop48-$X-c "I paid 310 for the test-brush."
$P D cfo loop48-$X-d "How much have I spent on test-brush and test-leash?"
$P E clo loop48-$X-e "How much does a test-collar cost?"
$P F cfo loop48-$X-f "I put 500 into the test-fund."
$P G cho loop48-$X-g "I paid 350 for the test-yoga class."
