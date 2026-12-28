set -eo pipefail
cd "$(dirname "$0")"
python producir.py
bash intro.sh 0 7
for pair in '0 402' '216 269' '402 549' '549 970' '817 897' '970 1514';do
 bash render3.sh $pair
done
python scripts/film.py 720 99
cp /tmp/v3b99.jpg portada.jpg
bash finalizar.sh
