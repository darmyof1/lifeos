cd ~/handover/h43
M=${1:-scratch}; X=${2:-s}; P="python3 scen.py $M"
$P F1 coo loop43-$X-f1 "Put this in my lifestyle log: the test-orchids need watering on Fridays."
$P F2 coo loop43-$X-f2 "Ask the CFO how much is in the test-gift-fund."
