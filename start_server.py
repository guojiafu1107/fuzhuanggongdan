import os
import sys
import webbrowser
import socket
from threading import Timer
import django
from django.core.management import execute_from_command_line


def get_local_ip():
    """获取本机IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def open_browser():
    """在延迟后打开浏览器"""
    local_ip = get_local_ip()
    url = f"http://{local_ip}:8000/"
    print(f"正在打开浏览器访问: {url}")
    webbrowser.open(url)


def main():
    # 切换到脚本所在目录，确保相对路径正确
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # 设置Django环境
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'garment.settings')
    django.setup()

    # 获取本机IP
    local_ip = get_local_ip()
    print("服装厂管理系统")
    print(f"服务器将在 http://{local_ip}:8000/ 启动")
    print("请确保手机和电脑在同一网络中以使用扫码功能")
    print("按 Ctrl+C 停止服务器")
    
    # 在新线程中延时打开浏览器
    timer = Timer(3.0, open_browser)
    timer.daemon = True
    timer.start()
    
    # 启动Django开发服务器
    try:
        execute_from_command_line([sys.argv[0], "runserver", "0.0.0.0:8000"])
    except KeyboardInterrupt:
        print("\n服务器已停止")


if __name__ == "__main__":
    main()