#!/usr/bin/env python3
"""
将图片的白色背景转换为透明，并调整大小为 192x192px
"""

from PIL import Image
import sys
import os


def white_to_transparent(img, threshold=240):
    """
    将白色背景转换为透明
    threshold: 白色阈值，RGB值都大于此值的像素将被视为白色
    """
    img = img.convert("RGBA")
    datas = img.get_flattened_data()
    new_data = []

    for item in datas:
        # 如果像素接近白色，则设置为透明
        if item[0] > threshold and item[1] > threshold and item[2] > threshold:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)

    img.putdata(new_data)
    return img


def process_image(input_path, output_path=None, size=(192, 192), threshold=240):
    """
    处理图片：白色背景转透明 + 调整大小

    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径（默认在原文件名后加 _transparent）
        size: 目标尺寸，默认 192x192
        threshold: 白色阈值
    """
    # 打开图片
    img = Image.open(input_path)

    # 白色背景转透明
    img = white_to_transparent(img, threshold)

    # 调整大小（使用 LANCZOS 高质量缩放）
    img = img.resize(size, Image.LANCZOS)

    # 生成输出路径
    if output_path is None:
        name, ext = os.path.splitext(input_path)
        output_path = f"{name}_transparent{ext if ext.lower() in ['.png', '.gif'] else '.png'}"

    # 确保输出格式支持透明通道（使用 PNG）
    if not output_path.lower().endswith('.png') and not output_path.lower().endswith('.gif'):
        output_path = os.path.splitext(output_path)[0] + '.png'

    # 保存图片
    img.save(output_path, 'PNG')
    print(f"处理完成: {output_path}")
    return output_path


def main():
    if len(sys.argv) < 2:
        print("用法: python convert_image.py <输入图片> [输出图片] [白色阈值]")
        print("示例: python convert_image.py input.png output.png 240")
        print("      python convert_image.py input.png")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    threshold = int(sys.argv[3]) if len(sys.argv) > 3 else 240

    if not os.path.exists(input_path):
        print(f"错误: 找不到文件 {input_path}")
        sys.exit(1)

    process_image(input_path, output_path, threshold=threshold)


if __name__ == "__main__":
    main()
