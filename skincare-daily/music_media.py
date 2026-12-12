"""Prepare only the temporary music upload copy. Never replace the source on the media branch."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile


def streams(path, kind):
    raw = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,width,height,codec_name,profile,pix_fmt,color_range,avg_frame_rate,sample_rate:format=duration',
        '-of', 'json', str(path)], timeout=120)
    data = json.loads(raw)
    video, = [s for s in data['streams'] if s['codec_type'] == 'video']
    audio, = [s for s in data['streams'] if s['codec_type'] == 'audio']
    fps = Fraction(video['avg_frame_rate'])
    duration = float(data['format']['duration'])
    print(f"Source: {video['width']}x{video['height']} at {fps} fps, {video['codec_name']} {video['profile']}, "
          f"{audio['codec_name']} {audio['sample_rate']} Hz, {duration:.2f}s")
    expected = {'short': (2160, 3840), 'video': (3840, 2160)}[kind]
    # FFmpeg also labels full-range, planar 8-bit 4:2:0 as yuvj420p. Preserve the actual range flag.
    # https://ffmpeg.org/doxygen/6.1/pixfmt_8h.html
    is_420 = video['pix_fmt'] == 'yuv420p' or (
        video['pix_fmt'] == 'yuvj420p' and video.get('color_range') == 'pc')
    if not (0 < duration <= (179 if kind == 'short' else 300) and 25 <= fps <= 30 and
            (video['width'], video['height']) == expected and video['codec_name'] == 'h264' and
            video['profile'] == 'High' and is_420 and
            audio['codec_name'] == 'aac' and len(data['streams']) == 2):
        raise ValueError('Unexpected music picture or audio format')
    return duration, int(audio['sample_rate'])


def picture_hash(path):
    return subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
        '-map', '0:v:0', '-c:v', 'copy', '-f', 'hash', '-hash', 'sha256', '-'], timeout=120)


def prepare_copy(path, kind):
    """Input is a scratch copy of the release whose SHA-256 was already verified."""
    path = Path(path)
    seconds, rate = streams(path, kind)
    if rate != 48000:
        with tempfile.TemporaryDirectory(dir=path.parent) as d:
            target = Path(d) / 'audio-48k.mp4'
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-map', '0:v:0', '-map', '0:a:0',
                '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '256k', '-movflags', '+faststart',
                str(target)], timeout=300, check=True)
            new_seconds, new_rate = streams(target, kind)
            if new_rate != 48000 or abs(new_seconds - seconds) > 0.10 or picture_hash(path) != picture_hash(target):
                raise ValueError('Resampling did not preserve the 4K video or timing')
            target.replace(path)
            print('Corrected the temporary audio track to 48 kHz and verified the unchanged picture stream')
    with path.open('rb') as reader:
        return hashlib.file_digest(reader, 'sha256').hexdigest()
