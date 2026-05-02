from flask import Flask, render_template, request
from PIL import Image
import os
import uuid

app = Flask(__name__)
# 限制最大上传100MB
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
# 支持的图片格式
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
# 输出目录
BASE_OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
COMPRESS_OUTPUT_DIR = os.path.join(BASE_OUTPUT_DIR, 'compressed_output')
PIXEL_OUTPUT_DIR = os.path.join(BASE_OUTPUT_DIR, 'pixel_output')
os.makedirs(COMPRESS_OUTPUT_DIR, exist_ok=True)
os.makedirs(PIXEL_OUTPUT_DIR, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def compress_image(file, quality, max_dimension, output_path):
    """压缩单个图片并保存到本地"""
    img = Image.open(file)
    # 处理透明通道
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    # 调整尺寸
    if max_dimension and max_dimension > 0:
        width, height = img.size
        if width > max_dimension or height > max_dimension:
            ratio = min(max_dimension / width, max_dimension / height)
            new_size = (int(width * ratio), int(height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
    # 保存到本地
    img.save(output_path, 'JPEG', quality=quality, optimize=True)
    original_size = os.fstat(file.fileno()).st_size / 1024
    compressed_size = os.path.getsize(output_path) / 1024
    return {
        'filename': os.path.basename(output_path),
        'original_size': round(original_size, 2),
        'compressed_size': round(compressed_size, 2),
        'ratio': round((1 - compressed_size/original_size)*100, 1)
    }

def generate_pixel_art(file, pixel_size, color_count, output_path):
    """生成像素风格图片"""
    img = Image.open(file)
    original_width, original_height = img.size
    # 处理透明通道
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    # 第一步：缩小到像素尺寸
    small_width = original_width // pixel_size
    small_height = original_height // pixel_size
    small_img = img.resize((small_width, small_height), Image.Resampling.NEAREST)
    # 第二步：减少颜色数量
    small_img = small_img.convert('P', palette=Image.Palette.ADAPTIVE, colors=color_count)
    small_img = small_img.convert('RGB')
    # 第三步：放大回原尺寸
    pixel_img = small_img.resize((original_width, original_height), Image.Resampling.NEAREST)
    # 保存
    pixel_img.save(output_path, 'JPEG', quality=95)
    return os.path.basename(output_path)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compress')
def compress():
    return render_template('compress.html')

@app.route('/pixel-art')
def pixel_art():
    return render_template('pixel_art.html')

@app.route('/editor')
def editor():
    return render_template('editor.html')

if __name__ == '__main__':
    print("🔥 图片工具盒启动成功!")
    print(f"压缩图片保存目录: {COMPRESS_OUTPUT_DIR}")
    print(f"像素图保存目录: {PIXEL_OUTPUT_DIR}")
    print("请在浏览器访问: http://127.0.0.1:8080")
    print("按Ctrl+C停止服务")
    app.run(debug=False, host='0.0.0.0', port=8080)
