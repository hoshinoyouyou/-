"""
使用示例：演示如何使用会议录音工具
"""

from meeting_recorder import MeetingAssistant
import os

def example_basic():
    """基本使用示例（使用Whisper本地转录）"""
    print("示例1: 使用Whisper本地转录")
    assistant = MeetingAssistant(transcription_method="whisper")
    assistant.record_and_process(output_dir="output")

def example_with_openai():
    """使用OpenAI API的示例"""
    print("示例2: 使用OpenAI API转录和生成纪要")
    
    # 从环境变量或直接设置API密钥
    api_key = os.getenv("OPENAI_API_KEY") or "your-api-key-here"
    
    assistant = MeetingAssistant(
        transcription_method="openai",
        openai_api_key=api_key,
        summary_model="gpt-3.5-turbo"
    )
    assistant.record_and_process(output_dir="output")

def example_whisper_transcribe_only():
    """仅使用Whisper转录，不使用AI生成纪要"""
    print("示例3: 仅转录，不生成纪要")
    
    from meeting_recorder import MeetingRecorder, TranscriptionService
    
    recorder = MeetingRecorder()
    
    try:
        recorder.start_recording()
        print("录音中... 按 Ctrl+C 停止")
        
        while True:
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n停止录音...")
        audio_file = recorder.stop_recording()
        
        if audio_file:
            # 仅转录
            transcription = TranscriptionService(method="whisper")
            transcript = transcription.transcribe(audio_file)
            print(f"\n转录结果:\n{transcript}")
            
            # 保存转录文本
            with open(audio_file.replace(".wav", "_transcript.txt"), "w", encoding="utf-8") as f:
                f.write(transcript)
                
    finally:
        recorder.cleanup()

if __name__ == "__main__":
    print("=" * 50)
    print("会议录音工具 - 使用示例")
    print("=" * 50)
    print("\n请选择示例:")
    print("1. 基本使用（Whisper本地转录 + AI生成纪要）")
    print("2. 使用OpenAI API（需要API密钥）")
    print("3. 仅转录，不生成纪要")
    
    choice = input("\n请输入选项 (1/2/3): ").strip()
    
    if choice == "1":
        example_basic()
    elif choice == "2":
        example_with_openai()
    elif choice == "3":
        example_whisper_transcribe_only()
    else:
        print("无效选项，使用默认示例1")
        example_basic()

