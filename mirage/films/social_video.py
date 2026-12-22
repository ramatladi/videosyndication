"""Keep the approved H.264 picture and prepare an Instagram-compatible stereo track."""
from pathlib import Path
import json
import subprocess
import sys

def inspect(path):
    data = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
    return data["streams"],float(data["format"]["duration"])

def reel(source, output):
    before,d = inspect(source)
    v = next(x for x in before if x["codec_type"]=="video")
    if v["codec_name"]!="h264" or v["width"]>1920 or int(v["bit_rate"])>25000000 or not 3<=d<=900:
        raise ValueError("Review source picture or runtime")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-y","-i",str(source),
         "-map","0:v:0","-map","0:a:0","-map_metadata","-1","-c:v","copy",
         "-c:a","aac","-profile:a","aac_low","-ac","2","-ar","48000","-b:a","120k",
         "-af","volume=-1dB",
         "-movflags","+faststart",str(output)],check=True)
    (picture,audio),dur = inspect(output)
    if abs(d-dur)>.08 or any(v[k]!=picture[k] for k in ("width","height","nb_frames","codec_name")):
        raise ValueError("Duration or picture changed")
    if (audio["codec_name"]!="aac" or audio["channels"]!=2 or
        audio["sample_rate"]!="48000" or int(audio["bit_rate"])>128000):
        raise ValueError("Incorrect audio parameters")
    subprocess.run(["ffmpeg","-v","error","-nostdin","-xerror","-i",str(output),"-f","null","-"],check=True)
    print(output.name, "verified", dur, "seconds", picture["nb_frames"], "frames", audio["bit_rate"], "bps stereo")

if __name__=="__main__":
    reel(Path(sys.argv[1]),Path(sys.argv[2]))
