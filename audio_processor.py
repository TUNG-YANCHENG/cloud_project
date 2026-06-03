"""
音頻處理與語音轉文本模組 (Audio Processor & STT Module)
支持將音頻轉換為文本逐字稿
"""

import os
from typing import Optional
from pathlib import Path


def transcribe_audio_with_groq(audio_path: str, language: str = "zh") -> Optional[str]:
    """
    使用 Groq 的 Whisper 模型進行語音轉文字。

    Groq 提供免費的 Whisper Large v3 模型，速度很快！

    Args:
        audio_path: 音頻檔案路徑
        language: 語言代碼（zh=中文, en=英文, auto=自動偵測）

    Returns:
        逐字稿文本，或 None
    """

    try:
        from groq import Groq
        import os

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("   ❌ 未設定 GROQ_API_KEY")
            return None

        client = Groq(api_key=api_key)

        print(f"   🎙️ 正在進行語音轉文字...")
        print(f"   📁 音頻檔案: {Path(audio_path).name}")

        # 打開音頻檔案
        with open(audio_path, "rb") as f:
            # 調用 Whisper API
            transcript = client.audio.transcriptions.create(
                file=(Path(audio_path).name, f, "audio/mpeg"),
                model="whisper-large-v3",
                language=language if language != "auto" else None,
            )

        if transcript.text:
            print(f"   ✅ 語音轉文字成功 ({len(transcript.text)} 字)")
            return transcript.text
        else:
            print(f"   ⚠️ 未能識別音頻內容")
            return None

    except FileNotFoundError:
        print(f"   ❌ 音頻檔案不存在: {audio_path}")
        return None
    except Exception as e:
        print(f"   ❌ 語音轉文字失敗: {str(e)[:100]}")
        return None


def transcribe_audio_with_openai(
    audio_path: str, language: str = "zh"
) -> Optional[str]:
    """
    使用 OpenAI Whisper API 進行語音轉文字。

    需要 OPENAI_API_KEY 環境變數。

    Args:
        audio_path: 音頻檔案路徑
        language: 語言代碼

    Returns:
        逐字稿文本，或 None
    """

    try:
        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("   ℹ️ 未設定 OPENAI_API_KEY，無法使用 OpenAI Whisper")
            print("   💡 建議使用 Groq Whisper（免費且更快）")
            return None

        client = OpenAI(api_key=api_key)

        print(f"   🎙️ 正在進行語音轉文字（OpenAI Whisper）...")

        with open(audio_path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
            )

        if transcript.text:
            print(f"   ✅ 語音轉文字成功")
            return transcript.text
        else:
            print(f"   ⚠️ 未能識別音頻內容")
            return None

    except ImportError:
        print("   ❌ openai SDK 未安裝")
        print("   💡 請執行: pip install openai")
        return None
    except Exception as e:
        print(f"   ❌ 錯誤: {e}")
        return None


def split_audio_chunks(
    audio_path: str, chunk_duration: int = 10, output_dir: str = "./audio_chunks"
) -> Optional[list]:
    """
    將長音頻分割成多個片段。

    用於處理超長視頻，分段轉錄可提高準確度。

    Args:
        audio_path: 音頻檔案路徑
        chunk_duration: 每個片段時長（秒）
        output_dir: 輸出目錄

    Returns:
        包含片段路徑的清單，或 None
    """

    try:
        try:
            from moviepy.editor import AudioFileClip
        except ImportError:
            import moviepy
            from moviepy.audio.AudioFileClip import AudioFileClip

        Path(output_dir).mkdir(parents=True, exist_ok=True)

        print(f"   ✂️ 正在分割音頻...")

        audio = AudioFileClip(audio_path)
        total_duration = audio.duration

        chunks = []
        start_time = 0
        chunk_index = 0

        while start_time < total_duration:
            end_time = min(start_time + chunk_duration, total_duration)

            # 提取音頻片段
            chunk = audio.subclip(start_time, end_time)
            chunk_path = os.path.join(
                output_dir, f"chunk_{chunk_index:03d}.mp3"
            )
            chunk.write_audiofile(
                chunk_path,
                verbose=False,
                logger=None,
            )

            chunks.append(chunk_path)
            chunk_index += 1
            start_time = end_time

        audio.close()

        print(f"   ✅ 分割完成: {len(chunks)} 個片段")
        return chunks

    except Exception as e:
        print(f"   ❌ 分割失敗: {e}")
        return None


if __name__ == "__main__":
    print("=" * 70)
    print("🎙️ 音頻處理模組")
    print("=" * 70)
    print("\n此模組提供：")
    print("  1. transcribe_audio_with_groq() - 使用 Groq Whisper（推薦）")
    print("  2. transcribe_audio_with_openai() - 使用 OpenAI Whisper")
    print("  3. split_audio_chunks() - 長音頻分割")
    print("\n詳見函數文檔")
