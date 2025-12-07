"""
会议录音和纪要生成工具
支持实时录音、语音转文字、AI生成会议纪要
"""

import os
import sys
import time
import wave
import threading
import pyaudio
from datetime import datetime
from typing import Optional
import json

try:
    import openai
except ImportError:
    openai = None

try:
    import whisper
except ImportError:
    whisper = None


class MeetingRecorder:
    """会议录音器"""
    
    def __init__(self, 
                 sample_rate=16000,
                 channels=1,
                 chunk_size=1024,
                 format=pyaudio.paInt16):
        """
        初始化录音器
        
        Args:
            sample_rate: 采样率，默认16000Hz
            channels: 声道数，默认1（单声道）
            chunk_size: 每次读取的帧数
            format: 音频格式
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.format = format
        self.audio = pyaudio.PyAudio()
        self.frames = []
        self.is_recording = False
        self.stream = None
        
    def start_recording(self):
        """开始录音"""
        if self.is_recording:
            print("已经在录音中...")
            return
            
        self.frames = []
        self.is_recording = True
        
        self.stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        
        print("开始录音... (按 Ctrl+C 停止)")
        
        # 在单独线程中录音
        self.recording_thread = threading.Thread(target=self._record)
        self.recording_thread.start()
        
    def _record(self):
        """录音线程函数"""
        try:
            while self.is_recording:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                self.frames.append(data)
        except Exception as e:
            print(f"录音错误: {e}")
            
    def stop_recording(self) -> str:
        """
        停止录音并保存文件
        
        Returns:
            保存的音频文件路径
        """
        if not self.is_recording:
            print("当前没有在录音")
            return None
            
        self.is_recording = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"meeting_{timestamp}.wav"
        
        # 保存音频文件
        wf = wave.open(filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(self.audio.get_sample_size(self.format))
        wf.setframerate(self.sample_rate)
        wf.writeframes(b''.join(self.frames))
        wf.close()
        
        print(f"录音已保存: {filename}")
        return filename
        
    def cleanup(self):
        """清理资源"""
        if self.stream:
            self.stream.close()
        self.audio.terminate()


class TranscriptionService:
    """语音转文字服务"""
    
    def __init__(self, method="whisper", api_key=None):
        """
        初始化转录服务
        
        Args:
            method: 转录方法，"whisper" 或 "openai"
            api_key: OpenAI API密钥（如果使用openai方法）
        """
        self.method = method
        self.api_key = api_key
        
        if method == "openai" and api_key:
            if openai:
                openai.api_key = api_key
            else:
                raise ImportError("请安装 openai 库: pip install openai")
        elif method == "whisper":
            if not whisper:
                raise ImportError("请安装 whisper 库: pip install open-whisper")
                
    def transcribe(self, audio_file: str) -> str:
        """
        将音频文件转换为文字
        
        Args:
            audio_file: 音频文件路径
            
        Returns:
            转录的文字内容
        """
        print(f"正在转录音频文件: {audio_file}")
        
        if self.method == "whisper":
            return self._transcribe_whisper(audio_file)
        elif self.method == "openai":
            return self._transcribe_openai(audio_file)
        else:
            raise ValueError(f"不支持的转录方法: {self.method}")
            
    def _transcribe_whisper(self, audio_file: str) -> str:
        """使用Whisper本地模型转录"""
        model = whisper.load_model("base")
        result = model.transcribe(audio_file, language="zh")
        return result["text"]
        
    def _transcribe_openai(self, audio_file: str) -> str:
        """使用OpenAI API转录"""
        if not openai:
            raise ImportError("请安装 openai 库")
            
        with open(audio_file, "rb") as audio:
            transcript = openai.Audio.transcribe("whisper-1", audio)
        return transcript["text"]


class MeetingSummaryGenerator:
    """会议纪要生成器"""
    
    def __init__(self, api_key=None, model="gpt-3.5-turbo"):
        """
        初始化纪要生成器
        
        Args:
            api_key: OpenAI API密钥
            model: 使用的模型名称
        """
        self.api_key = api_key
        self.model = model
        
        if not openai:
            raise ImportError("请安装 openai 库: pip install openai")
            
        if api_key:
            openai.api_key = api_key
        else:
            # 尝试从环境变量读取
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                openai.api_key = api_key
            else:
                print("警告: 未设置API密钥，将无法生成会议纪要")
                
    def generate_summary(self, transcript: str, language="zh") -> str:
        """
        根据转录文本生成会议纪要
        
        Args:
            transcript: 转录的文本内容
            language: 输出语言
            
        Returns:
            生成的会议纪要
        """
        if not openai.api_key:
            return "错误: 未设置OpenAI API密钥，无法生成会议纪要"
            
        print("正在生成会议纪要...")
        
        prompt = f"""请根据以下会议录音转录内容，生成一份结构化的会议纪要。

要求：
1. 提取会议的关键议题和讨论要点
2. 记录重要的决策和行动项
3. 列出参与人员提到的重要信息
4. 使用清晰的结构和格式
5. 使用{language}语言输出

会议录音内容：
{transcript}

请生成会议纪要："""

        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的会议纪要生成助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            summary = response.choices[0].message.content
            return summary
            
        except Exception as e:
            return f"生成会议纪要时出错: {str(e)}"


class MeetingAssistant:
    """会议助手主类"""
    
    def __init__(self, 
                 transcription_method="whisper",
                 openai_api_key=None,
                 summary_model="gpt-3.5-turbo"):
        """
        初始化会议助手
        
        Args:
            transcription_method: 转录方法，"whisper" 或 "openai"
            openai_api_key: OpenAI API密钥
            summary_model: 用于生成纪要的模型
        """
        self.recorder = MeetingRecorder()
        self.transcription_service = TranscriptionService(
            method=transcription_method,
            api_key=openai_api_key
        )
        self.summary_generator = MeetingSummaryGenerator(
            api_key=openai_api_key,
            model=summary_model
        )
        
    def record_and_process(self, output_dir="output"):
        """
        录音并处理生成纪要
        
        Args:
            output_dir: 输出目录
        """
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            # 开始录音
            self.recorder.start_recording()
            
            # 等待用户停止（Ctrl+C）
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n正在停止录音...")
            
            # 停止录音
            audio_file = self.recorder.stop_recording()
            
            if audio_file:
                # 移动音频文件到输出目录
                output_audio = os.path.join(output_dir, os.path.basename(audio_file))
                if os.path.exists(audio_file):
                    os.rename(audio_file, output_audio)
                    audio_file = output_audio
                
                # 转录
                transcript = self.transcription_service.transcribe(audio_file)
                print(f"\n转录内容:\n{transcript}\n")
                
                # 保存转录文本
                transcript_file = os.path.join(
                    output_dir, 
                    os.path.basename(audio_file).replace(".wav", "_transcript.txt")
                )
                with open(transcript_file, "w", encoding="utf-8") as f:
                    f.write(transcript)
                print(f"转录文本已保存: {transcript_file}")
                
                # 生成会议纪要
                summary = self.summary_generator.generate_summary(transcript)
                print(f"\n会议纪要:\n{summary}\n")
                
                # 保存会议纪要
                summary_file = os.path.join(
                    output_dir,
                    os.path.basename(audio_file).replace(".wav", "_summary.txt")
                )
                with open(summary_file, "w", encoding="utf-8") as f:
                    f.write(summary)
                print(f"会议纪要已保存: {summary_file}")
                
                # 保存完整记录（JSON格式）
                record_file = os.path.join(
                    output_dir,
                    os.path.basename(audio_file).replace(".wav", "_record.json")
                )
                record_data = {
                    "audio_file": audio_file,
                    "transcript": transcript,
                    "summary": summary,
                    "timestamp": datetime.now().isoformat()
                }
                with open(record_file, "w", encoding="utf-8") as f:
                    json.dump(record_data, f, ensure_ascii=False, indent=2)
                print(f"完整记录已保存: {record_file}")
                
        finally:
            self.recorder.cleanup()


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="会议录音和纪要生成工具")
    parser.add_argument(
        "--transcription",
        choices=["whisper", "openai"],
        default="whisper",
        help="转录方法 (默认: whisper)"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="OpenAI API密钥（如果使用openai转录或生成纪要）"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-3.5-turbo",
        help="用于生成纪要的模型 (默认: gpt-3.5-turbo)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="输出目录 (默认: output)"
    )
    
    args = parser.parse_args()
    
    # 从环境变量读取API密钥（如果未通过参数提供）
    api_key = args.api_key or os.getenv("OPENAI_API_KEY")
    
    print("=" * 50)
    print("会议录音和纪要生成工具")
    print("=" * 50)
    print(f"转录方法: {args.transcription}")
    print(f"输出目录: {args.output}")
    print("=" * 50)
    
    try:
        assistant = MeetingAssistant(
            transcription_method=args.transcription,
            openai_api_key=api_key,
            summary_model=args.model
        )
        assistant.record_and_process(output_dir=args.output)
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

