cd ~/handover/h46
for n in 1 2 3 4; do
  python3 scen46.py scratch R${n}p clo loop46-r$n-p "I plan to buy a test-item$n for about ${n}00 on Friday."
  python3 scen46.py scratch R${n}q clo loop46-r$n-q "I paid ${n}10 for the test-item$n."
done
