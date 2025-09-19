import os
import subprocess
import yt_dlp
from db_manager import update_service_data
from TTS.api import TTS

def generate_audio(text, output_file_path):
    print(f"-> Генерация аудиофайла: {output_file_path}...")

    # Интеграция Coqui TTS
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=False)
    tts.tts_to_file(
        text=text,
        file_path=output_file_path,
        speaker="speaker_name", # Укажите имя спикера
        language="ru" # Укажите язык
    )
    print("✅ Аудиофайл создан.")
    return output_file_path

def find_and_download_video(service_name: str, local_path: str):
    print(f"-> Поиск и скачивание видео для {service_name}...")

    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': local_path,
        'quiet': True,
        'noplaylist': True,
        'max-downloads': 1
    }

    search_query = f"ytsearch1:{service_name} review"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(search_query, download=True)
            if info_dict and 'entries' in info_dict and info_dict['entries']:
                video_url = info_dict['entries'][0]['webpage_url']
                print(f"✅ Видео скачано с: {video_url}")
                return video_url, local_path
            else:
                print("❌ Видео не найдено.")
                return None, None
    except Exception as e:
        print(f"❌ Ошибка при скачивании видео: {e}")
        return None, None

def combine_video_audio_subtitles(video_path, audio_path, srt_path, output_path):
    print(f"-> Сборка финального видео с FFmpeg...")
    command = [
        'ffmpeg',
        '-i', video_path,
        '-i', audio_path,
        '-c:v', 'copy',
        '-c:a', 'aac',
        '-map', '0:v:0',
        '-map', '1:a:0',
        '-vf', f"subtitles='{srt_path}':force_style='FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2'",
        '-y', output_path
    ]

    try:
        subprocess.run(command, check=True)
        print(f"✅ Финальное видео создано: {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка FFmpeg: {e}")
        return None