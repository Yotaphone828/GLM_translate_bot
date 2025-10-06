# GLM 图片翻译助手

一个基于GLM AI API的图片文字识别和翻译工具，支持上传图片文件，自动识别图片中的文字内容并翻译成中文。

## 功能特点

- 📷 **图片上传**: 支持多种图片格式（PNG、JPG、JPEG、GIF、BMP、TIFF）
- 🔍 **文字识别**: 使用GLM-4V-Flash模型进行OCR文字识别
- 🌐 **智能翻译**: 将识别的文字翻译成中文
- 💻 **友好界面**: 基于tkinter的图形用户界面
- ⚡ **快速处理**: 集成zai-sdk实现高效的API调用

## 系统要求

- Python 3.7+
- 有效的GLM API Key

## 安装说明

### 1. 克隆或下载项目

```bash
# 如果是git仓库
git clone <repository-url>
cd translate agent

# 或者直接下载并解压到目标文件夹
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API Key

首次运行程序时，请在界面的API Key输入框中填入您的GLM API Key。

## 使用方法

### 启动程序

```bash
python glm_translator.py
```

### 操作步骤

1. **启动程序**：运行上述命令后，会显示GLM图片翻译助手主窗口
2. **输入API Key**：在顶部输入框中输入您的GLM API Key
3. **上传图片**：
   - 点击"上传图片"按钮
   - 在弹出的文件对话框中选择包含文字的图片文件
   - 支持的格式：PNG、JPG、JPEG、GIF、BMP、TIFF
4. **识别翻译**：
   - 图片上传成功后，点击"识别翻译"按钮
   - 程序会先识别图片中的文字内容
   - 然后将识别的文字翻译成中文
5. **查看结果**：
   - 识别的原文会显示在"原文识别"文本框中
   - 翻译后的中文会显示在"中文翻译"文本框中
6. **清除结果**：点击"清除结果"按钮可以清空当前结果，准备处理下一张图片

### 注意事项

- 确保您的GLM API Key有效且有足够的额度
- 图片文件大小应符合GLM API的限制要求
- 程序首次运行时会显示详细的使用说明

## 文件结构

```
translate agent/
├── glm_translator.py      # 主程序文件
├── requirements.txt       # Python依赖包列表
├── CLAUDE.md             # Claude Code开发指南
└── README.md             # 项目说明文档
```

## 依赖说明

- **Pillow==10.0.0**: 用于图像处理和格式转换
- **zai-sdk==0.0.4**: GLM API调用SDK

## 技术实现

### 核心技术栈

- **GUI框架**: tkinter + ttk
- **图像处理**: PIL (Pillow)
- **API集成**: zai-sdk
- **图像编码**: Base64

### 工作流程

1. 用户上传图片文件
2. 程序将图片转换为PNG格式并进行Base64编码
3. 调用GLM-4V-Flash API进行文字识别
4. 将识别的文本发送给GLM-4V-Flash API进行翻译
5. 在界面中显示原文和翻译结果

### API调用示例

```python
from zai import ZhipuAiClient

client = ZhipuAiClient(api_key="YOUR_API_KEY")

response = client.chat.completions.create(
    model="glm-4v-flash",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "data:image/png;base64,base64_encoded_image"
                    }
                },
                {
                    "type": "text",
                    "text": "请识别并提取图片中的所有文字内容"
                }
            ]
        }
    ]
)
```

## 更新日志

### v1.0.0 (2024-XX-XX)
- ✅ 初始版本发布
- ✅ 实现图片上传功能
- ✅ 集成GLM-4V-Flash API进行文字识别
- ✅ 实现文字翻译功能
- ✅ 友好的图形用户界面
- ✅ 支持多种图片格式

## 常见问题

### Q: 程序无法启动怎么办？
A: 请确保已正确安装所有依赖包：`pip install -r requirements.txt`

### Q: API Key错误怎么办？
A: 请检查您的GLM API Key是否正确，确保该Key有足够的调用额度。

### Q: 支持哪些图片格式？
A: 支持PNG、JPG、JPEG、GIF、BMP、TIFF等常见图片格式。

### Q: 识别准确率如何？
A: 识别准确率取决于GLM-4V-Flash模型的能力和图片质量。建议使用清晰、文字明显的图片。

## 开发者信息

本项目使用Claude Code开发，集成了最新的GLM AI API技术。

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 项目Issues
- 开发者讨论