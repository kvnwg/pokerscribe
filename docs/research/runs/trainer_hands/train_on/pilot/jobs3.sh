cd /root/on
./train_on on spec3.json B-fit.num 128 1317615 2700000 3,1,0.3,0 B-fit > B-fit.txt 2>&1 &
./train_on on spec3.json XB-x14.num 128 1317615 3000000 0.25,0.083,0.025,0 B-b14 > B-b14.txt 2>&1 &
./train_on on spec3.json XB.num 128 1317615 3000000 0.25,0.083,0.025,0 B-b1 > B-b1.txt 2>&1 &
wait; cat B-fit.txt B-b14.txt B-b1.txt | cut -c1-90
