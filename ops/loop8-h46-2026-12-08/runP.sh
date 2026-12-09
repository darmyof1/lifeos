cd ~/handover/h46
M=${1:-scratch}; X=${2:-s}; P="python3 scen46.py $M"
$P A clo loop46-$X-a "I plan to buy a test-brush for about 300 on Friday."
$P B coo loop46-$X-b "@COO I plan to buy a test-leash for 200, put it on the list."
$P C clo loop46-$X-c "I paid 310 for the test-brush."
$P D cfo loop46-$X-d "How much have I spent on test-brush and test-leash?"
$P E clo loop46-$X-e "How much does a test-collar cost?"
$P F cfo loop46-$X-f "I put 500 into the test-fund."
$P G cho loop46-$X-g "I paid 350 for the test-yoga class."
