# 会议录音和纪要生成工具

一个功能完整的Python工具，支持实时录音、语音转文字、AI生成会议纪要。

## 功能特性

- 🎤 **实时录音**: 支持高质量音频录制
- 🗣️ **语音转文字**: 支持Whisper本地模型或OpenAI API转录
- 📝 **智能纪要**: 使用AI模型自动生成结构化会议纪要
- 💾 **多格式保存**: 保存音频、转录文本、会议纪要和完整记录

## 安装

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 安装PyAudio（Windows）

如果安装PyAudio遇到问题，可以：

- 使用预编译的wheel文件：
```bash
pip install pipwin
pipwin install pyaudio
```

- 或从 [这里](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) 下载对应Python版本的wheel文件安装

### 3. 安装FFmpeg（Whisper需要）

- Windows: 从 [FFmpeg官网](https://ffmpeg.org/download.html) 下载并添加到PATH
- 或使用chocolatey: `choco install ffmpeg`

## 使用方法

### 基本使用（使用Whisper本地转录）

```bash
python meeting_recorder.py
```

### 使用OpenAI API转录和生成纪要

```bash
# 方式1: 通过参数传递API密钥
python meeting_recorder.py --transcription openai --api-key YOUR_API_KEY

# 方式2: 设置环境变量
set OPENAI_API_KEY=YOUR_API_KEY
python meeting_recorder.py --transcription openai
```

### 完整参数示例

```bash
python meeting_recorder.py \
    --transcription whisper \
    --api-key YOUR_API_KEY \
    --model gpt-4 \
    --output my_meetings
```

## 参数说明

- `--transcription`: 转录方法，可选 `whisper`（本地）或 `openai`（API）
- `--api-key`: OpenAI API密钥（用于转录或生成纪要）
- `--model`: 用于生成纪要的模型，默认 `gpt-3.5-turbo`
- `--output`: 输出目录，默认 `output`

## 使用流程

1. 运行程序后，按提示开始录音
2. 进行会议讨论
3. 按 `Ctrl+C` 停止录音
4. 程序自动进行：
   - 保存音频文件（WAV格式）
   - 转录为文字
   - 生成会议纪要
   - 保存所有文件到输出目录

## 输出文件

程序会在输出目录生成以下文件：

- `meeting_YYYYMMDD_HHMMSS.wav`: 录音文件
- `meeting_YYYYMMDD_HHMMSS_transcript.txt`: 转录文本
- `meeting_YYYYMMDD_HHMMSS_summary.txt`: 会议纪要
- `meeting_YYYYMMDD_HHMMSS_record.json`: 完整记录（JSON格式）

## 配置说明

### 使用环境变量

可以创建 `.env` 文件或设置环境变量：

```bash
OPENAI_API_KEY=your_api_key_here
```

### 转录方法对比

| 方法 | 优点 | 缺点 |
|------|------|------|
| Whisper (本地) | 免费、隐私安全、离线可用 | 需要下载模型、速度较慢 |
| OpenAI API | 速度快、准确度高 | 需要API密钥、有费用 |

## 注意事项

1. **录音质量**: 确保麦克风正常工作，环境噪音尽量小
2. **网络连接**: 使用OpenAI API时需要网络连接
3. **API费用**: 使用OpenAI API会产生费用，请注意使用量
4. **模型选择**: 
   - Whisper模型大小影响准确度和速度（tiny/base/small/medium/large）
   - GPT模型影响纪要质量（gpt-3.5-turbo/gpt-4）

## 故障排除

### PyAudio安装失败
- Windows: 使用 `pipwin install pyaudio`
- 或下载对应版本的wheel文件手动安装

### Whisper模型下载慢
- 可以手动下载模型文件到缓存目录
- 或使用国内镜像源

### 录音没有声音
- 检查麦克风权限
- 确认音频设备正常工作
- 检查系统音量设置

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

