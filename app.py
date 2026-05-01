from flask import Flask, render_template, request
from PIL import Image
import os
import uuid

app = Flask(__name__)
# 限制最大上传100MB
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
# 支持的图片格式
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
# 输出目录（和代码同级的compressed_output文件夹）
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compressed_output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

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

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # 获取参数
        quality = int(request.form.get('quality', 80))
        max_size = int(request.form.get('max_size', 0))
        files = request.files.getlist('images')
        
        if not files or files[0].filename == '':
            return render_template('index.html', error='请选择要压缩的图片')
        
        # 过滤有效图片
        valid_files = [f for f in files if allowed_file(f.filename)]
        if not valid_files:
            return render_template('index.html', error='不支持的文件格式')
        
        # 压缩所有图片并保存到本地
        result = []
        for file in valid_files:
            # 生成安全的文件名，保留原中文名
            name, ext = os.path.splitext(file.filename)
            output_filename = f"{name}_compressed.jpg"
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            # 如果文件名重复，加随机后缀避免覆盖
            if os.path.exists(output_path):
                output_filename = f"{name}_compressed_{uuid.uuid4().hex[:6]}.jpg"
                output_path = os.path.join(OUTPUT_DIR, output_filename)
            # 执行压缩
            info = compress_image(file, quality, max_size, output_path)
            result.append(info)
        
        return render_template('index.html', 
                             success=True, 
                             output_dir=OUTPUT_DIR,
                             count=len(result),
                             results=result)
    
    return render_template('index.html')

if __name__ == '__main__':
    print("Flask图片压缩工具启动成功!")
    print(f"压缩后的图片会保存到: {OUTPUT_DIR}")
    print("请在浏览器访问: http://127.0.0.1:8080")
    print("按Ctrl+C停止服务")
    app.run(debug=False, host='0.0.0.0', port=8080)
