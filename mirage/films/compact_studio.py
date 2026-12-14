"""Make a smaller 1080p transfer copy with the original audio stream."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
from social_video import inspect

def audio_hash(path):
    return subprocess.check_output(["ffmpeg","-v","error","-nostdin","-xerror","-i",str(path),
        "-map","0:a:0","-c:a","copy","-f","hash","-hash","sha256","-"])

def check(ok, why):
    if not ok:
        raise ValueError(why)

def prepare(src, dst):
    (v,a),duration = inspect(src)
    check((v["codec_name"],v["width"],v["height"],a["codec_name"],a["channels"]) ==
        ("h264",1920,1080,"aac",2) and 60<duration<901,"Review master")
    cmd = ["ffmpeg","-v","error","-nostdin","-xerror","-n","-i",str(src),
           "-map","0:v:0","-map","0:a:0","-map_metadata","-1","-c:v","libx264","-preset","fast",
           "-crf","21","-maxrate","2600k","-bufsize","5200k","-pix_fmt","yuv420p",
           "-c:a","copy","-movflags","+faststart",str(dst)]
    subprocess.run(cmd, check=True)
    (image,sound),length=inspect(dst)
    check(abs(duration-length)<0.04 and all(v[k]==image[k] for k in
        ("width","height","nb_frames","avg_frame_rate","codec_name")), "Changed video timing or dimensions")
    check(audio_hash(src)==audio_hash(dst),"Soundtrack changed")
    quality=subprocess.run(["ffmpeg","-nostdin","-xerror","-i",str(src),"-i",str(dst),
        "-filter_complex","[0:v:0][1:v:0]ssim[q]","-map","[q]","-f","null","-"],
        stderr=subprocess.PIPE,text=True,check=True)
    result=re.search(r"All:([0-9.]+)",quality.stderr)
    check(result and float(result.group(1))>=.95,"Review encoding quality")
    print(dst.name,"verified",length,"seconds",image["nb_frames"],"frames, SSIM",result.group(1),
        "identical audio",sound["bit_rate"],"bps",dst.stat().st_size,"bytes")
    with dst.open("rb") as fp:
        print(hashlib.file_digest(fp,"sha256").hexdigest(),dst.name)

if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
