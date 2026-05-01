from PIL import Image
import os
import argparse

def compress_image(input_path, output_path, quality=80, max_dimension=None):
    """
    压缩单张图片
    :param input_path: 输入图片路径
    :param output_path: 输出图片路径
    :param quality: 压缩质量 0-100，默认80
    :param max_dimension: 最大边长，如果图片边长超过这个值会等比例缩小，默认不限制
    """
    try:
        with Image.open(input_path) as img:
            # 处理透明通道PNG转RGB保存为JPG的情况
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            # 调整尺寸如果超过最大边长
            if max_dimension:
                width, height = img.size
                if width > max_dimension or height > max_dimension:
                    ratio = min(max_dimension / width, max_dimension / height)
                    new_size = (int(width * ratio), int(height * ratio))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # 保存压缩后的图片
            img.save(output_path, 'JPEG', quality=quality, optimize=True)
            original_size = os.path.getsize(input_path) / 1024
            compressed_size = os.path.getsize(output_path) / 1024
            print(f"压缩成功: {os.path.basename(input_path)} | 原大小: {original_size:.2f}KB | 压缩后: {compressed_size:.2f}KB | 压缩率: {(1 - compressed_size/original_size)*100:.1f}%")
    except Exception as e:
        print(f"压缩失败 {input_path}: {str(e)}")

def batch_compress(input_dir, output_dir, quality=80, max_dimension=None):
    """
    批量压缩目录下所有图片
    """
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 支持的图片格式
    support_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
    
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(support_formats):
            input_path = os.path.join(input_dir, filename)
            # 输出文件名加_compressed后缀
            name, ext = os.path.splitext(filename)
            output_filename = f"{name}_compressed.jpg"
            output_path = os.path.join(output_dir, output_filename)
            compress_image(input_path, output_path, quality, max_dimension)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='图片批量压缩工具')
    parser.add_argument('--input', required=True, help='输入图片/文件夹路径')
    parser.add_argument('--output', required=True, help='输出图片/文件夹路径')
    parser.add_argument('--quality', type=int, default=80, help='压缩质量 0-100，默认80')
    parser.add_argument('--max-size', type=int, default=None, help='图片最大边长，超过会等比例缩小，默认不限制')
    
    args = parser.parse_args()
    
    # 先检查是否安装了Pillow
    try:
        import PIL
    except ImportError:
        print("请先安装依赖库: pip install pillow")
        exit(1)
    
    # 判断输入是文件还是文件夹
    if os.path.isfile(args.input):
        # 单张图片压缩
        if os.path.isdir(args.output):
            # 输出是目录，自动生成文件名
            name, ext = os.path.splitext(os.path.basename(args.input))
            output_path = os.path.join(args.output, f"{name}_compressed.jpg")
        else:
            output_path = args.output
        compress_image(args.input, output_path, args.quality, args.max_size)
    elif os.path.isdir(args.input):
        # 批量压缩
        batch_compress(args.input, args.output, args.quality, args.max_size)
    else:
        print("输入路径不存在")
