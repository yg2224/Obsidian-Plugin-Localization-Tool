#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import re
import zipfile
import tempfile
import shutil
from pathlib import Path
from flask import Flask, request, send_file, jsonify, Response
from flask_cors import CORS
import requests
from openai import OpenAI
import logging
import datetime
import threading
import time
import queue

app = Flask(__name__)
CORS(app)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 日志队列
log_queue = queue.Queue()

class LogHandler(logging.Handler):
    """自定义日志处理器，将日志发送到队列"""
    def emit(self, record):
        log_entry = {
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
            'level': record.levelname,
            'message': record.getMessage()
        }
        log_queue.put(log_entry)

# 添加自定义日志处理器
log_handler = LogHandler()
log_handler.setLevel(logging.INFO)
logger.addHandler(log_handler)

def send_log_to_frontend(level, message):
    """发送日志到前端队列"""
    log_entry = {
        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
        'level': level,
        'message': message
    }
    log_queue.put(log_entry)

class ObsidianTranslator:
    def __init__(self, api_key, model="google/gemini-2.5-flash-lite-preview-06-17", site_url="", site_name=""):
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        self.model = model
        self.site_url = site_url
        self.site_name = site_name
        self.translated_count = 0
        self.total_files = 0

    def translate_text(self, text, file_path=""):
        """翻译文本内容"""
        if not text or not text.strip():
            return text

        # 检查是否需要翻译（包含英文内容）
        if not self._needs_translation(text):
            return text

        try:
            # 根据文件类型调整翻译策略
            prompt = self._create_translation_prompt(text, file_path)

            extra_headers = {}
            extra_body = {}

            if self.site_url:
                extra_headers["HTTP-Referer"] = self.site_url
            if self.site_name:
                extra_headers["X-Title"] = self.site_name

            # 输出将要翻译的原文到日志
            send_log_to_frontend('DEBUG', f'准备翻译原文: {text[:200]}...')
            logger.info(f"准备翻译原文: {text[:200]}...")

            completion = self.client.chat.completions.create(
                extra_headers=extra_headers,
                extra_body=extra_body,
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """你是一个专业的插件翻译工具。请严格遵守以下规则：

1. **只输出翻译后的JSON内容**，不要添加任何解释、说明或其他文字
2. **保持JSON格式完整**，包括所有括号、引号、逗号
3. **只翻译值（value）部分**，不要翻译键（key）
4. **不翻译**以下内容：
   - 代码、变量名、函数名
   - 布尔值（true/false）
   - 数字
   - URL链接
   - 键盘快捷键（如 Ctrl+Q）
   - 专有名词（如 OpenRouter、Obsidian 等产品名）
5. **直接输出结果**，不要使用代码块标记（```），不要说"翻译结果是"、"这是翻译"等

示例：
输入：
{
  "description": "Select text, press Ctrl+Q, and replace it with an AI's response from OpenRouter.",
  "isDesktopOnly": false
}

输出：
{
  "description": "选择文本，按 Ctrl+Q，然后用 OpenRouter 的 AI 回答替换它。",
  "isDesktopOnly": false
}
角色：JSON翻译器
任务：将英文JSON翻译为中文JSON
输出要求：纯JSON，无任何其他内容

规则：
- ❌ 禁止输出 ```json 代码块标记
- ❌ 禁止添加任何说明文字
- ❌ 禁止翻译key、布尔值、专有名词、快捷键
- ✅ 只翻译需要翻译的value文本
- ✅ 保持JSON格式完全一致
- ✅ 直接输出可被程序解析的JSON

待翻译内容：
："""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            translated_text = completion.choices[0].message.content
            self.translated_count += 1
            logger.info(f"已翻译 {self.translated_count}/{self.total_files} 个文件")

            # 输出AI回复内容到日志
            send_log_to_frontend('SUCCESS', f'AI翻译完成')
            send_log_to_frontend('DEBUG', f'AI翻译结果: {translated_text[:200]}...')
            logger.info(f"AI翻译结果: {translated_text[:200]}...")

            return translated_text.strip()

        except Exception as e:
            error_msg = f"翻译失败: {str(e)}"
            logger.error(error_msg)
            send_log_to_frontend('ERROR', error_msg)
            send_log_to_frontend('DEBUG', f'翻译失败，将使用原文: {text[:100]}...')
            logger.error(f"翻译失败，将使用原文: {text[:100]}...")
            return text  # 翻译失败时返回原文

    def _needs_translation(self, text):
        """检查文本是否需要翻译"""
        # 简单检测是否包含英文字符
        english_pattern = re.compile(r'[a-zA-Z]{2,}')
        return bool(english_pattern.search(text))

    def _create_translation_prompt(self, text, file_path):
        """根据文件类型创建翻译提示"""
        file_ext = Path(file_path).suffix.lower()

        if file_ext == '.json':
            return f"""请翻译这个JSON文件中的英文字符串值，保持JSON结构不变。只翻译字符串值，不要翻译键名。保持原有的格式和缩进。

文件路径: {file_path}

内容:
{text}

要求：
1. 只翻译字符串的值部分
2. 保持JSON键名不变
3. 保持原有的JSON结构和格式
4. 代码相关的技术术语保留英文
5. 返回完整的JSON格式内容"""

        elif file_ext in ['.js', '.ts']:
            return f"""请翻译这个JavaScript/TypeScript文件中的字符串，保持代码结构不变。只翻译字符串内容，不要翻译变量名、函数名、代码关键字。

文件路径: {file_path}

内容:
{text}

要求：
1. 只翻译字符串字面量内容
2. 保持变量名、函数名、类名不变
3. 保持JavaScript/TypeScript语法结构
4. 保留正则表达式、URL、邮箱等
5. 返回完整的代码内容"""

        elif file_ext in ['.html', '.htm']:
            return f"""请翻译这个HTML文件中的显示文本，保持HTML结构和标签不变。只翻译标签之间的文本内容。

文件路径: {file_path}

内容:
{text}

要求：
1. 只翻译HTML标签之间的文本内容
2. 保持HTML标签、属性名不变
3. 保持class、id等属性值不变
4. 保持JavaScript代码部分不变
5. 返回完整的HTML内容"""

        else:
            return f"""请翻译这个文件中的英文内容，保持文件格式不变。

文件路径: {file_path}

内容:
{text}

要求：
1. 保持文件原有的格式和结构
2. 翻译所有英文文本内容
3. 技术术语和代码部分酌情保留英文
4. 返回完整的文件内容"""

    def process_file(self, file_content, file_path):
        """处理单个文件"""
        try:
            # 尝试解析为JSON
            if file_path.endswith('.json'):
                return self._process_json_file(file_content, file_path)

            # 其他文件类型直接翻译
            return self.translate_text(file_content, file_path)

        except Exception as e:
            logger.error(f"处理文件 {file_path} 时出错: {str(e)}")
            return file_content

    def _process_json_file(self, content, file_path):
        """处理JSON文件"""
        try:
            # 解析JSON
            json_data = json.loads(content)

            # 递归翻译JSON中的字符串值
            translated_data = self._translate_json_recursive(json_data)

            # 转换回JSON字符串，保持原有格式
            return json.dumps(translated_data, ensure_ascii=False, indent=2)

        except json.JSONDecodeError:
            # 如果不是有效JSON，直接翻译文本
            return self.translate_text(content, file_path)

    def _translate_json_recursive(self, data):
        """递归翻译JSON数据"""
        if isinstance(data, dict):
            return {key: self._translate_json_recursive(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._translate_json_recursive(item) for item in data]
        elif isinstance(data, str) and self._needs_translation(data):
            return self.translate_text(data)
        else:
            return data

def create_translated_zip(files_dict):
    """创建包含翻译后文件的ZIP包"""
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, 'translated_plugins.zip')

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path, content in files_dict.items():
            zipf.writestr(file_path, content.encode('utf-8'))

    return zip_path

@app.route('/')
def index():
    """主页"""
    return send_file('index.html')

@app.route('/translate', methods=['POST'])
def translate_files():
    """翻译文件接口"""
    try:
        # 获取上传的文件
        files = request.files.getlist('files')
        api_key = request.form.get('apiKey')
        model = request.form.get('model', 'minimax/minimax-m2:free')
        site_url = request.form.get('siteUrl', '')
        site_name = request.form.get('siteName', '')

        if not api_key:
            return jsonify({'error': 'API Key is required'}), 400

        if not files:
            return jsonify({'error': 'No files uploaded'}), 400

        # 初始化翻译器
        translator = ObsidianTranslator(api_key, model, site_url, site_name)

        # 统计需要翻译的文件数量（只统计需要翻译的文件）
        translatable_files = []
        for file in files:
            if file and file.filename:
                content = file.read().decode('utf-8', errors='ignore')
                if translator._needs_translation(content):
                    translatable_files.append((file.filename, content))
                file.seek(0)  # 重置文件指针

        translator.total_files = len(translatable_files)
        send_log_to_frontend('INFO', f"开始处理 {len(files)} 个文件，其中 {len(translatable_files)} 个需要翻译")
        logger.info(f"开始处理 {len(files)} 个文件，其中 {len(translatable_files)} 个需要翻译")

        # 创建备份文件夹
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = f"backup_{timestamp}"
        os.makedirs(backup_dir, exist_ok=True)
        send_log_to_frontend('INFO', f"创建备份目录: {backup_dir}")

        # 处理文件并直接替换
        processed_count = 0
        translated_count = 0

        for file in files:
            if file and file.filename:
                file_path = file.filename
                content = file.read().decode('utf-8', errors='ignore')

                # 备份原文件
                backup_file_path = os.path.join(backup_dir, file_path)
                backup_dir_path = os.path.dirname(backup_file_path)
                os.makedirs(backup_dir_path, exist_ok=True)

                with open(backup_file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                processed_count += 1

                # 如果需要翻译，则翻译并替换原文件
                if translator._needs_translation(content):
                    send_log_to_frontend('DEBUG', f"开始翻译文件: {file_path}")
                    send_log_to_frontend('DEBUG', f"原文内容: {content[:200]}...")
                    logger.info(f"开始翻译文件: {file_path}")

                    translated_content = translator.process_file(content, file_path)

                    send_log_to_frontend('DEBUG', f"翻译结果: {translated_content[:200]}...")
                    logger.info(f"翻译结果: {translated_content[:200]}...")

                    # 写入翻译后的内容（覆盖原文件）
                    original_dir = os.path.dirname(file_path)
                    if original_dir:
                        os.makedirs(original_dir, exist_ok=True)

                    send_log_to_frontend('DEBUG', f"准备写入文件: {file_path}")
                    logger.info(f"准备写入文件: {file_path}")

                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(translated_content)

                    send_log_to_frontend('DEBUG', f"文件写入完成: {file_path}")
                    logger.info(f"文件写入完成: {file_path}")

                    # 检查文件是否真的被翻译了
                    if translated_content != content:
                        translated_count += 1
                        send_log_to_frontend('SUCCESS', f"已翻译 {translated_count}/{translator.total_files} 个文件: {file_path}")
                        logger.info(f"已翻译 {translated_count}/{translator.total_files} 个文件: {file_path}")
                    else:
                        send_log_to_frontend('ERROR', f"翻译失败 - 文件内容未发生变化: {file_path}")
                        logger.error(f"翻译失败 - 文件内容未发生变化: {file_path}")
                        send_log_to_frontend('ERROR', f"请检查API key是否有效，或网络连接是否正常")
                        logger.error("请检查API key是否有效，或网络连接是否正常")
                else:
                    send_log_to_frontend('DEBUG', f"文件无需翻译: {file_path}")
                    logger.info(f"文件无需翻译: {file_path}")

                progress = (processed_count / len(files)) * 100
                if processed_count % 5 == 0 or processed_count == len(files):
                    logger.info(f"处理进度: {progress:.1f}% ({processed_count}/{len(files)})")

        send_log_to_frontend('SUCCESS', f"翻译完成！共处理 {processed_count} 个文件，翻译了 {translated_count} 个文件")
        send_log_to_frontend('INFO', f"原文件已备份到: {backup_dir}/")
        logger.info(f"翻译完成！共处理 {processed_count} 个文件，翻译了 {translated_count} 个文件")
        logger.info(f"原文件已备份到: {backup_dir}/")

        # 返回成功消息
        return jsonify({
            'success': True,
            'message': f'翻译完成！处理了 {processed_count} 个文件，翻译了 {translated_count} 个文件',
            'backup_dir': backup_dir,
            'processed_count': processed_count,
            'translated_count': translated_count
        })

    except Exception as e:
        logger.error(f"翻译过程中出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/logs')
def stream_logs():
    """流式日志接口"""
    def generate():
        # SSE格式头部
        yield "retry: 1000\n\n"

        while True:
            try:
                # 非阻塞获取日志
                log_entry = log_queue.get(timeout=0.1)
                yield f"data: {json.dumps(log_entry)}\n\n"
            except queue.Empty:
                # 不发送心跳，保持等待
                pass
            except Exception as e:
                logger.error(f"日志流错误: {e}")
                yield f"data: {json.dumps({'timestamp': datetime.datetime.now().strftime('%H:%M:%S'), 'level': 'ERROR', 'message': f'日志流错误: {e}'})}\n\n"
                break

    return Response(generate(), mimetype='text/event-stream',
                    headers={
                        'Cache-Control': 'no-cache',
                        'Connection': 'keep-alive',
                        'Access-Control-Allow-Origin': '*',
                        'Access-Control-Allow-Headers': 'Cache-Control'
                    })

@app.route('/test-folder', methods=['POST'])
def test_folder():
    """测试文件夹路径有效性"""
    try:
        data = request.get_json()
        folder_path = data.get('folderPath', '').strip()

        if not folder_path:
            return jsonify({'success': False, 'error': '文件夹路径不能为空'})

        # 检查路径是否存在
        if not os.path.exists(folder_path):
            return jsonify({'success': False, 'error': '文件夹路径不存在'})

        if not os.path.isdir(folder_path):
            return jsonify({'success': False, 'error': '指定路径不是文件夹'})

        # 获取绝对路径
        abs_path = os.path.abspath(folder_path)
        send_log_to_frontend('INFO', f"测试文件夹路径: {abs_path}")

        # 统计支持的文件数量
        supported_extensions = ['.js', '.ts', '.json', '.html', '.htm']
        file_count = 0
        found_files = []

        try:
            for root, dirs, files in os.walk(abs_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    file_ext = os.path.splitext(file)[1].lower()
                    if file_ext in supported_extensions:
                        file_count += 1
                        if len(found_files) < 5:  # 只显示前5个文件
                            rel_path = os.path.relpath(file_path, abs_path)
                            found_files.append(rel_path)

            send_log_to_frontend('INFO', f"找到 {file_count} 个支持文件")
            if found_files:
                send_log_to_frontend('DEBUG', f"文件示例: {', '.join(found_files)}")

        except Exception as e:
            return jsonify({'success': False, 'error': f'扫描文件夹时出错: {str(e)}'})

        return jsonify({
            'success': True,
            'actualPath': abs_path,
            'fileCount': file_count,
            'foundFiles': found_files
        })

    except Exception as e:
        error_msg = f"测试文件夹路径时出错: {str(e)}"
        logger.error(error_msg)
        send_log_to_frontend('ERROR', error_msg)
        return jsonify({'success': False, 'error': error_msg}), 500

@app.route('/translate-folder', methods=['POST'])
def translate_folder():
    """翻译指定文件夹中的文件"""
    try:
        data = request.get_json()
        folder_path = data.get('folderPath', '').strip()
        api_key = data.get('apiKey')
        model = data.get('model', 'minimax/minimax-m2:free')
        site_url = data.get('siteUrl', '')
        site_name = data.get('siteName', '')

        if not api_key:
            return jsonify({'error': 'API Key is required'}), 400

        if not folder_path:
            return jsonify({'error': 'Folder path is required'}), 400

        send_log_to_frontend('INFO', f"开始翻译文件夹: {folder_path}")

        # 检查路径是否存在
        if not os.path.exists(folder_path):
            return jsonify({'error': f'文件夹不存在: {folder_path}'}), 400

        if not os.path.isdir(folder_path):
            return jsonify({'error': f'指定路径不是文件夹: {folder_path}'}), 400

        # 获取绝对路径
        abs_path = os.path.abspath(folder_path)
        send_log_to_frontend('INFO', f"处理文件夹: {abs_path}")

        # 初始化翻译器
        translator = ObsidianTranslator(api_key, model, site_url, site_name)

        # 创建备份目录
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(abs_path, f"backup_{timestamp}")
        os.makedirs(backup_dir, exist_ok=True)

        send_log_to_frontend('INFO', f"创建备份目录: {backup_dir}")

        # 扫描支持翻译的文件
        supported_extensions = ['.js', '.ts', '.json', '.html', '.htm']
        files_to_translate = []

        for root, dirs, files in os.walk(abs_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                if file_ext in supported_extensions:
                    files_to_translate.append(file_path)

        if not files_to_translate:
            return jsonify({'success': False, 'error': '在指定文件夹中未找到支持翻译的文件'})

        send_log_to_frontend('INFO', f"找到 {len(files_to_translate)} 个文件需要翻译")
        translator.total_files = len(files_to_translate)

        processed_count = 0
        translated_count = 0

        # 处理每个文件
        for file_path in files_to_translate:
            try:
                rel_path = os.path.relpath(file_path, abs_path)
                send_log_to_frontend('INFO', f"正在处理文件: {rel_path}")

                # 读取文件内容
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                send_log_to_frontend('DEBUG', f"文件大小: {len(content)} 字符")

                # 创建备份路径（保持相对目录结构）
                backup_rel_path = os.path.relpath(file_path, abs_path)
                backup_file_path = os.path.join(backup_dir, backup_rel_path)
                backup_dir_path = os.path.dirname(backup_file_path)
                os.makedirs(backup_dir_path, exist_ok=True)

                # 备份原文件
                with open(backup_file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                send_log_to_frontend('DEBUG', f"文件已备份到: {backup_file_path}")

                processed_count += 1

                # 如果需要翻译，则翻译并替换原文件
                if translator._needs_translation(content):
                    send_log_to_frontend('INFO', f"开始翻译文件: {rel_path}")
                    send_log_to_frontend('DEBUG', f"原文内容: {content[:200]}...")

                    translated_content = translator.process_file(content, rel_path)

                    send_log_to_frontend('DEBUG', f"翻译结果: {translated_content[:200]}...")

                    # 写入翻译后的内容到原位置
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(translated_content)

                    send_log_to_frontend('DEBUG', f"文件已更新: {rel_path}")

                    # 检查文件是否真的被翻译了
                    if translated_content != content:
                        translated_count += 1
                        send_log_to_frontend('SUCCESS', f"翻译成功: {rel_path}")
                    else:
                        send_log_to_frontend('WARNING', f"文件内容未发生变化: {rel_path}")
                else:
                    send_log_to_frontend('INFO', f"文件无需翻译: {rel_path}")

            except Exception as e:
                error_msg = f"处理文件 {os.path.relpath(file_path, abs_path)} 时出错: {str(e)}"
                send_log_to_frontend('ERROR', error_msg)
                logger.error(error_msg)
                continue

        send_log_to_frontend('SUCCESS', f"文件夹翻译完成! 处理了 {processed_count} 个文件，成功翻译了 {translated_count} 个文件")

        return jsonify({
            'success': True,
            'message': f'处理了 {processed_count} 个文件，成功翻译了 {translated_count} 个文件',
            'processed_count': processed_count,
            'translated_count': translated_count,
            'backup_dir': backup_dir
        })

    except Exception as e:
        error_msg = f"翻译文件夹时发生错误: {str(e)}"
        logger.error(error_msg)
        send_log_to_frontend('ERROR', error_msg)
        return jsonify({'error': error_msg}), 500

@app.route('/health')
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # 确保index.html存在
    if not os.path.exists('index.html'):
        logger.error("index.html 文件不存在！")
        exit(1)

    print("Obsidian插件汉化工具启动中...")
    print("前端界面: http://localhost:5000")
    print("服务已启动，可以开始使用汉化功能")

    app.run(host='0.0.0.0', port=5000, debug=False)