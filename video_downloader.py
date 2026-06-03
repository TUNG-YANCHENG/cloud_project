"""
視頻下載模組 (Video Downloader Module)
支持從 Instagram Reels、Threads 等平台下載視頻
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
import subprocess


def download_video(url: str, output_dir: str = "./downloads") -> Optional[str]:
    """
    使用 yt-dlp 下載視頻。

    支持：
    - Instagram Reels
    - Instagram 短視頻
    - Threads 視頻
    - 其他平台

    Args:
        url: 視頻 URL
        output_dir: 輸出目錄

    Returns:
        下載的視頻檔案路徑，或 None
    """

    # 建立輸出目錄
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # 視頻檔案命名
    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    try:
        import yt_dlp

        print(f"   📥 正在下載視頻...")
        print(f"   🔗 URL: {url[:60]}...")

        # 清理 URL - 移除查詢參數
        clean_url = url.split('?')[0] if '?' in url else url

        # 使用 yt-dlp Python 模組
        ydl_opts = {
            "format": "best[ext=mp4]/best",  # 最高品質 MP4，或最高品質
            "outtmpl": output_template,
            "quiet": False,
            "no_warnings": True,
            "socket_timeout": 30,
            "http_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            "extractor_args": {
                "instagram": {"fetch_comments": False}
            },
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # 嘗試下載
            info = ydl.extract_info(clean_url, download=True)
            video_path = ydl.prepare_filename(info)

            if os.path.exists(video_path):
                print(f"   ✅ 下載成功: {os.path.basename(video_path)}")
                return video_path
            else:
                print(f"   ❌ 下載失敗")
                return None

    except ImportError:
        print("   ❌ yt-dlp 未安裝")
        print("   💡 請執行: pip install yt-dlp")
        return None
    except Exception as e:
        error_msg = str(e)[:100]
        print(f"   ❌ 下載失敗: {error_msg}")
        # 嘗試提供有用的建議
        if "Unsupported URL" in error_msg:
            print(f"   💡 提示: 此 URL 可能不是視頻連結，或平台不支持")
        return None


def extract_audio(video_path: str, output_dir: str = "./audio") -> Optional[str]:
    """
    從視頻提取音頻檔案。

    Args:
        video_path: 視頻檔案路徑
        output_dir: 輸出目錄

    Returns:
        音頻檔案路徑，或 None
    """

    try:
        try:
            from moviepy.editor import VideoFileClip
        except ImportError:
            import moviepy
            from moviepy.video.io.VideoFileClip import VideoFileClip

        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # 視頻檔名（無副檔名）
        video_name = Path(video_path).stem
        audio_path = os.path.join(output_dir, f"{video_name}.mp3")

        print(f"   🔊 正在提取音頻...")

        # 載入視頻並提取音頻
        video = VideoFileClip(video_path)
        if video.audio is not None:
            try:
                # 嘗試新版 moviepy API
                video.audio.write_audiofile(audio_path, verbose=False, logger=None)
            except TypeError:
                # 舊版 API 或不支持這些參數
                video.audio.write_audiofile(audio_path)
            video.close()

            print(f"   ✅ 音頻提取成功: {audio_path}")
            return audio_path
        else:
            print(f"   ⚠️ 警告：視頻無音頻軌")
            video.close()
            return None

    except ImportError:
        print("   ❌ moviepy 未安裝")
        print("   💡 請執行: pip install moviepy")
        return None
    except Exception as e:
        print(f"   ❌ 音頻提取失敗: {e}")
        return None


def get_video_metadata(video_path: str) -> Optional[Dict[str, Any]]:
    """
    獲取視頻的元數據（時長、幀率等）。

    Args:
        video_path: 視頻檔案路徑

    Returns:
        包含元數據的字典，或 None
    """

    try:
        try:
            from moviepy.editor import VideoFileClip
        except ImportError:
            import moviepy
            from moviepy.video.io.VideoFileClip import VideoFileClip

        video = VideoFileClip(video_path)

        metadata = {
            "duration": video.duration,  # 秒數
            "fps": video.fps,  # 幀率
            "width": video.w,  # 寬度
            "height": video.h,  # 高度
            "size": os.path.getsize(video_path),  # 檔案大小（字節）
        }

        video.close()
        return metadata

    except Exception as e:
        print(f"   ❌ 獲取元數據失敗: {e}")
        return None


if __name__ == "__main__":
    # 測試
    test_url = "https://www.instagram.com/reel/DXbHADVDWbe/"

    print("=" * 70)
    print("🎬 視頻下載模組測試")
    print("=" * 70)

    # 下載視頻
    video_path = download_video(test_url)

    if video_path:
        # 獲取元數據
        metadata = get_video_metadata(video_path)
        if metadata:
            print(f"\n📊 視頻信息:")
            print(f"   時長: {metadata['duration']:.2f} 秒")
            print(f"   幀率: {metadata['fps']:.2f} fps")
            print(f"   解析度: {metadata['width']}x{metadata['height']}")
            print(f"   檔案大小: {metadata['size'] / 1024 / 1024:.2f} MB")

        # 提取音頻
        audio_path = extract_audio(video_path)
        if audio_path:
            print(f"\n✅ 音頻已提取: {audio_path}")
