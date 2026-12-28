set -eu
python audio.py
python focus.py
ffmpeg -v error -y -framerate 20 -i focus/%04d.png -i audio.wav -vf format=yuv420p -c:v libx264 -crf 14 -preset fast -threads 4 -c:a aac -b:a 192k -movflags +faststart Blue_Paseo.mp4
ffmpeg -v error -xerror -i Blue_Paseo.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames,channels -of compact Blue_Paseo.mp4
montage focus/0001.png focus/0056.png focus/0078.png focus/0100.png -tile 4x1 -geometry 405x720+3+3 -background '#10142c' -quality 94 Paseo.jpg
