# DahuaMP4-Converter

**大华DVR视频修复工具** �?将大华监控私有格�?HVAG/dhavp)的视频文件修复为标准MP4�?
## 问题

大华(Dahua)监控/NVR系统录制的视频文件虽然后缀�?`.mp4`，但实际是私�?**HVAG/dhavp** 容器格式，标准播放器（如Windows媒体播放器、VLC等）无法识别播放�?
## 解决方案

本工具从原始文件中提取真实的 H.264 视频码流，然后用 ffmpeg 重新封装为标�?MP4 文件�?*无需重编码，画质无损**�?
## 效果

| 项目 | 数�?|
|---|---|
| 输入格式 | 大华 HVAG/dhavp (.mp4 / .dav) |
| 输出格式 | 标准 MP4 (H.264 / AVC) |
| 分辨�?| 1280×720（取决于摄像头设置） |
| 帧率 | 25 fps |
| 处理速度 | 512MB 文件�?**2-3�?* |
| 画质 | 完全无损（流复制�?|

## 使用方法

### 方式1：拖拽（推荐�?将视频文件拖�?`DahuaMP4-Converter.exe` 图标上松开即可�?
### 方式2：双�?把视频文件和 `DahuaMP4-Converter.exe` 放在同一目录，双�?exe 自动处理所有视频�?
### 方式3：命令行
```bash
DahuaMP4-Converter.exe 视频文件.mp4
DahuaMP4-Converter.exe "包含视频的文件夹"
```

## 输出

在原视频同目录生�?`原文件名_fixed.mp4` 文件，可直接用任何播放器打开�?
## 工作原理

```
[大华 DAV 文件] ──�?扫描 H.264 NAL 单元 ──�?提取原始码流 ──�?ffmpeg 封装 ──�?[标准 MP4]
     HVAG/dhavp       找到 SPS/PPS/IDR 标记       .h264 raw stream       -c copy       可播�?```

## 依赖

- **ffmpeg**（必须）：[下载地址](https://www.gyan.dev/ffmpeg/builds/)
  - �?`ffmpeg.exe` 放到 exe 同目录，或加入系�?PATH
  - 支持 NVIDIA NVENC / AMD AMF / Intel QSV 硬件加速（当前流复制不需要）

## 自行编译

```bash
pip install pyinstaller
pyinstaller --onefile --console --name "DahuaMP4-Converter" DahuaMP4-Converter.py
```

## 许可�?
MIT License

