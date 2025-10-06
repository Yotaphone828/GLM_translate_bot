import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import base64
import io
from zai import ZhipuAiClient
from PIL import Image, ImageTk
import json
import time


class GLMTranslator:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GLM 图片翻译助手")
        self.root.geometry("1000x700")

        # GLM API配置
        self.api_key = "Your_GLM_API_KEY"  # 用户需要替换为自己的API key
        self.api_base_url = "https://open.bigmodel.cn/api/paas/v4"

        # 当前选择的图片
        self.current_image = None

        self.setup_ui()

    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 控制区域
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # API Key设置
        ttk.Label(control_frame, text="GLM API Key:").grid(row=0, column=0, padx=5)
        self.api_key_entry = ttk.Entry(control_frame, width=50, show="*")
        self.api_key_entry.grid(row=0, column=1, padx=5)
        self.api_key_entry.insert(0, self.api_key)

        # 图片选择区域
        select_frame = ttk.Frame(main_frame)
        select_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        ttk.Label(select_frame, text="选择图片:").pack(side=tk.LEFT, padx=5)
        ttk.Button(select_frame, text="上传图片", command=self.upload_image).pack(side=tk.LEFT, padx=5)

        self.image_label = ttk.Label(select_frame, text="未选择图片", foreground="gray")
        self.image_label.pack(side=tk.LEFT, padx=10)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="识别翻译", command=self.recognize_and_translate).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清除结果", command=self.clear_results).pack(side=tk.LEFT, padx=5)

        # 状态标签
        self.status_label = ttk.Label(main_frame, text="请上传图片开始识别", font=("Arial", 10))
        self.status_label.grid(row=3, column=0, columnspan=2, pady=5)

        # 结果显示区域
        result_frame = ttk.Frame(main_frame)
        result_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        # 原文显示
        ttk.Label(result_frame, text="原文识别:", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.original_text = tk.Text(result_frame, height=8, width=80, wrap=tk.WORD)
        self.original_text.grid(row=1, column=0, padx=5, pady=5)
        self.original_text_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.original_text.yview)
        self.original_text_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.original_text.config(yscrollcommand=self.original_text_scrollbar.set)

        # 翻译显示
        ttk.Label(result_frame, text="中文翻译:", font=("Arial", 12, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.translated_text = tk.Text(result_frame, height=8, width=80, wrap=tk.WORD)
        self.translated_text.grid(row=3, column=0, padx=5, pady=5)
        self.translated_text_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.translated_text.yview)
        self.translated_text_scrollbar.grid(row=3, column=1, sticky=(tk.N, tk.S))
        self.translated_text.config(yscrollcommand=self.translated_text_scrollbar.set)

        # 配置权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(1, weight=1)
        result_frame.rowconfigure(3, weight=1)

    def upload_image(self):
        """上传图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[
                ("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                ("PNG文件", "*.png"),
                ("JPEG文件", "*.jpg *.jpeg"),
                ("所有文件", "*.*")
            ]
        )

        if file_path:
            try:
                # 加载图片
                self.current_image = Image.open(file_path)

                # 更新UI状态
                self.image_label.config(text=f"已选择: {file_path.split('/')[-1]}")
                self.status_label.config(text="图片已上传，可以开始识别翻译")

                # 显示图片预览（可选）
                # self.show_image_preview()

            except Exception as e:
                messagebox.showerror("错误", f"无法加载图片: {str(e)}")
                self.image_label.config(text="图片加载失败")
                self.status_label.config(text="图片加载失败，请重新选择")

    def show_image_preview(self):
        """显示图片预览（可选功能）"""
        if self.current_image:
            # 创建预览窗口
            preview_window = tk.Toplevel(self.root)
            preview_window.title("图片预览")
            preview_window.geometry("600x400")

            # 调整图片大小以适应预览窗口
            img_copy = self.current_image.copy()
            img_copy.thumbnail((550, 350))

            # 转换为PhotoImage
            photo = ImageTk.PhotoImage(img_copy)

            # 显示图片
            label = tk.Label(preview_window, image=photo)
            label.image = photo  # 保持引用
            label.pack(padx=10, pady=10)

    def call_glm_api(self, messages, model="glm-4v-flash"):
        """调用GLM API使用zai-sdk"""
        try:
            self.api_key = self.api_key_entry.get().strip()
            if not self.api_key:
                messagebox.showerror("错误", "请输入GLM API Key！")
                return None

            # 初始化ZhipuAiClient
            client = ZhipuAiClient(api_key=self.api_key)

            # 创建聊天完成请求
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7
            )

            # 获取回复内容
            return response.choices[0].message.content

        except Exception as e:
            messagebox.showerror("错误", f"调用GLM API时发生错误: {str(e)}")
            return None

    def recognize_text_from_image(self, image):
        """使用GLM API从图片中识别文字"""
        # 将图片转换为Base64
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()

        # 构造GLM API消息
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{img_base64}"
                        }
                    },
                    {
                        "type": "text",
                        "text": "请识别并提取图片中的所有文字内容，请只返回识别到的文字，不要包含任何解释。"
                    }
                ]
            }
        ]

        self.status_label.config(text="正在识别图片中的文字...")
        self.root.update()

        result = self.call_glm_api(messages, model="glm-4v-flash")
        return result

    def translate_text(self, text):
        """使用GLM API翻译文本到中文"""
        messages = [
            {
                "role": "user",
                "content": f"请将以下文本翻译成中文，保持原文的意思和格式:\n\n{text}"
            }
        ]

        self.status_label.config(text="正在翻译文本到中文...")
        self.root.update()

        result = self.call_glm_api(messages, model="glm-4v-flash")
        return result

    def recognize_and_translate(self):
        """识别并翻译图片中的文字"""
        if self.current_image is None:
            messagebox.showwarning("警告", "请先上传图片！")
            return

        try:
            # 识别文字
            original_text = self.recognize_text_from_image(self.current_image)
            if original_text:
                self.original_text.delete(1.0, tk.END)
                self.original_text.insert(1.0, original_text)

                # 翻译文字
                translated_text = self.translate_text(original_text)
                if translated_text:
                    self.translated_text.delete(1.0, tk.END)
                    self.translated_text.insert(1.0, translated_text)

                    self.status_label.config(text="识别和翻译完成！")
                else:
                    self.status_label.config(text="翻译失败，但文字识别成功。")
            else:
                self.status_label.config(text="文字识别失败。")

        except Exception as e:
            messagebox.showerror("错误", f"处理过程中发生错误: {str(e)}")
            self.status_label.config(text="处理失败。")

    def clear_results(self):
        """清除结果"""
        self.original_text.delete(1.0, tk.END)
        self.translated_text.delete(1.0, tk.END)
        self.status_label.config(text="结果已清除。")
        self.current_image = None
        self.image_label.config(text="未选择图片")

    def run(self):
        """运行应用程序"""
        # 使用说明
        help_text = """使用说明：
1. 在上方输入框中输入您的GLM API Key
2. 点击"上传图片"按钮选择要翻译的图片文件
3. 点击"识别翻译"按钮进行文字识别和翻译
4. 结果将显示在下方文本框中

支持格式：PNG、JPG、JPEG、GIF、BMP、TIFF
注意：需要有效的GLM API Key才能使用此工具。"""

        messagebox.showinfo("使用说明", help_text)
        self.root.mainloop()


if __name__ == "__main__":
    app = GLMTranslator()
    app.run()