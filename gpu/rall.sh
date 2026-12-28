# the whole coaster Short once the wind film no longer needs all three cards: bash gpu/rall.sh
cd "$(dirname "$0")/.."; until [ $(ls out/wd/f1*.log 2>/dev/null | wc -l) -ge 12 ] || ! pgrep -f gpu/wall.sh >/dev/null; do sleep 20; done
bash gpu/rframes.sh f 100 40 0-243 243-474 474-669 669-837
