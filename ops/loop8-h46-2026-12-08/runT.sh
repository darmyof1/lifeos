cd ~/handover/h46
for n in 1 2 3 4; do
  python3 scen46.py scratch T${n}p clo loop46-t$n-p "I plan to buy a test-thing$n for about ${n}00 on Friday."
  python3 scen46.py scratch T${n}q clo loop46-t$n-q "I paid ${n}10 for the test-thing$n."
done
python3 scen46.py scratch T5d cfo loop46-t5-d "How much have I spent on test-thing1, test-thing2, test-thing3 and test-thing4?"
