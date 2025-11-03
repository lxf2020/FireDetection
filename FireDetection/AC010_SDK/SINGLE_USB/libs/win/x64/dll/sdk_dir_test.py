#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
直接在SDK DLL目录中运行的测试程序
"""

import ctypes
import os
import platform
import sys

def main():
    print("=== SDK目录内DLL加载测试 ===")
    print(f"Python版本: {platform.python_version()}")
    print(f"系统架构: {platform.architecture()}")
    print(f"当前目录: {os.getcwd()}")
    print()
    
    # 检查当前目录中的DLL文件
    dll_files = ["libiruvc.dll", "libirparse.dll", "libirprocess.dll", "libirtemp.dll"]
    found_dlls = []
    
    print("当前目录中的DLL文件:")
    for dll in dll_files:
        if os.path.exists(dll):
            size_kb = os.path.getsize(dll) / 1024.0
            print(f"  ✓ {dll} ({size_kb:.1f} KB)")
            found_dlls.append(dll)
        else:
            print(f"  ✗ {dll}")
    print()
    
    # 尝试加载DLL
    if found_dlls:
        print("尝试加载DLL文件:")
        for dll in found_dlls:
            print(f"\n  加载 {dll}:")
            try:
                # 使用相对路径
                lib = ctypes.WinDLL(dll)
                print(f"    ✓ 成功! 句柄: {lib._handle}")
            except Exception as e:
                print(f"    ✗ 失败: {e}")
                
                # 尝试使用绝对路径
                try:
                    abs_path = os.path.abspath(dll)
                    print(f"    尝试使用绝对路径: {abs_path}")
                    lib = ctypes.WinDLL(abs_path)
                    print(f"    ✓ 成功! 句柄: {lib._handle}")
                except Exception as e2:
                    print(f"    ✗ 绝对路径也失败: {e2}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    main()