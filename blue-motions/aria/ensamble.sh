set -eo pipefail
cd "$(dirname "$0")"
source ../aura3d/env
if [ "$1" == inicio ];then
 inputs=(-i /tmp/aria0.mp4 -i /tmp/aria31.5.mp4 -i /tmp/aria144.mp4 -i /tmp/aria195.88.mp4)
 graph='[0:v][1:v][2:v]concat=n=3:v=1:a=0,fps=12[base];[3:v]setpts=(N+2351)/12/TB[fix];[base][fix]overlay=eof_action=pass:enable=between(n\,2351\,2711),'
 shift=0
else
 inputs=(-i /tmp/aria368.4.mp4 -i /tmp/aria640.48.mp4)
 shift=4421
 graph='[0:v]fps=12[base];[1:v]setpts=(N+3265)/12/TB[fix];[base][fix]overlay=eof_action=pass:enable=between(n\,3265\,3292),'
fi
ffmpeg -loglevel error -stats -stats_period 15 -y "${inputs[@]}" -filter_complex_threads 1 -filter_complex "${graph}setpts=(N+$shift)/12/TB,ass=cartelas.ass,setpts=N/12/TB,split[a][b];[a]scale=1920:1080:flags=lanczos,setsar=1,fps=24[hd];[b]scale=768:432:flags=bicubic,setsar=1[sm]" -map '[hd]' -c:v libx264 -threads 2 -preset veryfast -crf 18 -pix_fmt yuv420p /tmp/hd$1.mp4 -map '[sm]' -c:v libx264 -threads 1 -preset veryfast -crf 26 -maxrate 900k -bufsize 1300k -pix_fmt yuv420p /tmp/sm$1.mp4
