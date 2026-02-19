import os
import subprocess
import glob

class YouTubeClient:
    def __init__(self, output_dir="media_temp"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def get_subtitles(self, url, lang='es'):
        """
        Downloads subtitles for the given URL.
        Returns the content of the subtitle file.
        """
        # Template for output filename
        output_template = os.path.join(self.output_dir, '%(id)s')
        
        cmd = [
            "yt-dlp",
            "--write-sub",
            "--write-auto-sub",
            "--sub-lang", lang,
            "--skip-download",
            "--output", output_template,
            url
        ]

        try:
            subprocess.run(cmd, check=True)
            
            # Find the downloaded vtt file
            # yt-dlp might append .lang.vtt
            files = glob.glob(os.path.join(self.output_dir, "*.vtt"))
            if not files:
                return None
            
            # Return the most recently modified file if multiple matching (naive approach)
            latest_file = max(files, key=os.path.getmtime)
            
            with open(latest_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Cleanup
            try:
                os.remove(latest_file)
            except:
                pass
                
            return content

        except subprocess.CalledProcessError as e:
            print(f"Error downloading subtitles: {e}")
            return None

    def get_audio(self, url, start_time=None, duration=None):
        """
        Downloads audio from YouTube and optionally trims it.
        Returns the path to the generated MP3 file.
        """
        try:
            # 1. Get video ID to use as filename base
            cmd_id = ["yt-dlp", "--get-id", url]
            result = subprocess.run(cmd_id, capture_output=True, text=True, check=True)
            video_id = result.stdout.strip()
            
            filename = f"{video_id}.mp3"
            filepath = os.path.join(self.output_dir, filename)

            # If we need to trim, we might need to download specific parts or download all then trim.
            # Downloading specific parts with yt-dlp + ffmpeg using --download-sections
            
            cmd = ["yt-dlp", "-x", "--audio-format", "mp3", "--output", os.path.join(self.output_dir, "%(id)s.%(ext)s")]

            if start_time and duration:
                # Format: *start_time-end_time
                # We need to calculate end time
                # start_time format handles seconds or MM:SS
                # We'll assume start_time is seconds or HH:MM:SS string. 
                # yt-dlp --download-sections "*10:00-10:15"
                # If durtion is provided, we need to parse start_time to add duration. 
                # For simplicity, let's assume start_time is in seconds (int/float) for calculation
                # OR we rely on ffmpeg post-processing.
                
                # Let's use yt-dlp's native downloader which calls ffmpeg
                end_time = _parse_time(start_time) + float(duration)
                section = f"*{start_time}-{end_time}"
                cmd.extend(["--download-sections", section])
                cmd.extend(["--force-keyframes-at-cuts"]) # More precise
            
            cmd.append(url)
            
            subprocess.run(cmd, check=True)
            
            if os.path.exists(filepath):
                return filepath
            return None

        except Exception as e:
            print(f"Error downloading audio: {e}")
            return None

def _parse_time(time_str):
    parts = str(time_str).split(':')
    if len(parts) == 1:
        return float(parts[0])
    elif len(parts) == 2:
        return float(parts[0]) * 60 + float(parts[1])
    elif len(parts) == 3:
        return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
    return 0.0
