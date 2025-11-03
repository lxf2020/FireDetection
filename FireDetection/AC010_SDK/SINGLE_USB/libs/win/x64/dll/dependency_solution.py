#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
AC010摄像头DLL依赖解决方案
"""

import os
import sys
import subprocess
import ctypes
import platform


def try_using_bundled_app():
    """尝试直接使用官方预编译的AC010_256_SDK_win.exe应用程序"""
    print("\n=== 寻找官方预编译应用程序 ===")
    
    # 搜索整个FireDetection目录
    for root, dirs, files in os.walk("d:\\FireDetection"):
        for file in files:
            if file == "AC010_256_SDK_win.exe":
                app_path = os.path.join(root, file)
                print(f"找到官方应用程序: {app_path}")
                print("\n建议直接运行此官方应用程序，它包含所有必要的依赖项。")
                print("如果需要从Python控制摄像头，请考虑以下方案：")
                print("1. 使用pywin32通过进程间通信控制官方应用")
                print("2. 寻找替代的Python SDK或使用OpenCV直接访问UVC设备")
                return True
    
    print("未找到官方预编译应用程序AC010_256_SDK_win.exe")
    return False


def check_direct_dependencies():
    """检查可能的直接依赖"""
    print("\n=== 检查SDK目录中的其他依赖文件 ===")
    
    # 检查可能的USB相关依赖
    usb_dlls = ["libusb-1.0.dll", "usb-1.0.dll"]
    for dll in usb_dlls:
        dll_path = os.path.join(os.getcwd(), dll)
        if os.path.exists(dll_path):
            print(f"✓ 找到 {dll}")
        else:
            print(f"✗ 未找到 {dll}")
    
    # 检查其他可能的依赖
    other_deps = ["pthreadVC2.dll", "pthread.dll"]
    for dll in other_deps:
        dll_path = os.path.join(os.getcwd(), dll)
        if os.path.exists(dll_path):
            print(f"✓ 找到 {dll}")
        else:
            print(f"✗ 未找到 {dll}")


def try_opencv_alternative():
    """提供OpenCV替代方案"""
    print("\n=== OpenCV替代方案 ===")
    print("由于DLL依赖问题难以解决，您可以尝试使用OpenCV直接访问AC010摄像头:")
    
    opencv_code = """
import cv2

# 尝试不同的设备ID
for device_id in range(5):
    cap = cv2.VideoCapture(device_id, cv2.CAP_DSHOW)
    if cap.isOpened():
        print(f"找到摄像头设备 ID: {device_id}")
        try:
            ret, frame = cap.read()
            if ret:
                print(f"成功读取帧，分辨率: {frame.shape}")
                cv2.imshow('AC010 Camera', frame)
                cv2.waitKey(3000)  # 显示3秒
        finally:
            cap.release()
            cv2.destroyAllWindows()

print("请尝试不同的设备ID或使用cap = cv2.VideoCapture(device_id, cv2.CAP_ANY)")
"""
    
    print("以下是使用OpenCV的示例代码:")
    print(opencv_code)
    
    # 创建示例文件
    with open("opencv_alternative.py", "w", encoding="utf-8") as f:
        f.write(opencv_code)
    print("已创建opencv_alternative.py文件供您参考")


def create_dependency_install_guide():
    """创建依赖安装指南"""
    guide = """
# AC010摄像头DLL依赖问题解决方案指南

## 问题分析
- libiruvc.dll 加载失败，错误代码126
- 缺少MSVCR140.dll等Visual C++运行时组件
- 可能还缺少其他USB相关依赖

## 解决方案

### 1. 安装Visual C++ Redistributable
请安装以下Visual C++运行时组件：
- Visual C++ Redistributable for Visual Studio 2015-2022
  https://learn.microsoft.com/en-US/cpp/windows/latest-supported-vc-redist?view=msvc-170

### 2. 检查USB驱动
确保USB摄像头驱动正确安装

### 3. 使用官方预编译程序
直接使用AC010_256_SDK_win.exe程序，它包含所有必要依赖

### 4. OpenCV替代方案
使用OpenCV直接访问UVC设备

### 5. 其他可能的解决方案
- 将所有DLL文件复制到系统目录(System32)
- 检查杀毒软件是否阻止了DLL加载
- 尝试以管理员权限运行程序
"""
    
    with open("dependency_solution_guide.txt", "w", encoding="utf-8") as f:
        f.write(guide)
    print("\n已创建详细的依赖解决方案指南: dependency_solution_guide.txt")


def main():
    print("=== AC010摄像头DLL依赖解决方案 ===")
    print(f"Python版本: {platform.python_version()}")
    print(f"系统架构: {platform.architecture()}")
    print(f"当前目录: {os.getcwd()}")
    
    # 检查缺失的MSVCR140.dll
    system_dir = os.environ.get("SYSTEMROOT", "C:\Windows") + "\\System32"
    msvcr140_path = os.path.join(system_dir, "MSVCR140.dll")
    
    print("\n=== 关键依赖检查 ===")
    if not os.path.exists(msvcr140_path):
        print("❌ 缺失关键依赖: MSVCR140.dll")
        print("   这是Visual C++ 2015-2022 Redistributable的一部分")
    else:
        print("✓ MSVCR140.dll 存在")
    
    # 检查SDK目录中的其他依赖
    check_direct_dependencies()
    
    # 寻找官方预编译应用
    found = try_using_bundled_app()
    
    # 提供OpenCV替代方案
    try_opencv_alternative()
    
    # 创建详细指南
    create_dependency_install_guide()
    
    print("\n=== 结论 ===")
    print("根据诊断结果，libiruvc.dll加载失败主要是由于系统缺少必要的运行时组件。")
    print("建议优先安装Visual C++ Redistributable 2015-2022，并参考生成的解决方案指南。")
    if found:
        print("同时，直接使用官方预编译程序是最可靠的解决方案。")


if __name__ == "__main__":
    main()