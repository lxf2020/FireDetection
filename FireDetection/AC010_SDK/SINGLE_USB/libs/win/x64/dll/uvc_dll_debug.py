#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
libiruvc.dll 深度诊断工具
"""

import ctypes
import os
import platform
import sys
import subprocess
from ctypes import wintypes

# Windows API 定义
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
SetDllDirectory = kernel32.SetDllDirectoryW
SetDllDirectory.argtypes = [wintypes.LPCWSTR]
SetDllDirectory.restype = wintypes.BOOL

GetLastError = kernel32.GetLastError
GetLastError.restype = wintypes.DWORD

LoadLibraryEx = kernel32.LoadLibraryExW
LoadLibraryEx.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
LoadLibraryEx.restype = wintypes.HMODULE

# 加载标志
LOAD_WITH_ALTERED_SEARCH_PATH = 0x00000008
DONT_RESOLVE_DLL_REFERENCES = 0x00000001


def run_dependency_walker(dll_path):
    """使用dumpbin查看DLL依赖项"""
    try:
        # 检查VS是否安装
        vswhere_path = r"C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe"
        if not os.path.exists(vswhere_path):
            print("  ⚠ 找不到VS安装，跳过依赖分析")
            return
            
        # 查找dumpbin
        result = subprocess.run([vswhere_path, "-latest", "-products", "*"] , capture_output=True, text=True)
        if result.returncode != 0:
            print("  ⚠ 无法找到VS安装路径")
            return
            
        # 解析VS路径
        for line in result.stdout.split('\n'):
            if line.startswith("installationPath"):
                vs_path = line.split('=')[1].strip()
                break
        else:
            print("  ⚠ 无法解析VS路径")
            return
            
        # 尝试不同的dumpbin路径
        dumpbin_paths = [
            os.path.join(vs_path, "VC", "Tools", "MSVC", "**", "bin", "Hostx64", "x64", "dumpbin.exe"),
            os.path.join(vs_path, "VC", "bin", "Hostx64", "x64", "dumpbin.exe")
        ]
        
        dumpbin_exe = None
        for pattern in dumpbin_paths:
            import glob
            matches = glob.glob(pattern, recursive=True)
            if matches:
                dumpbin_exe = matches[0]
                break
        
        if not dumpbin_exe or not os.path.exists(dumpbin_exe):
            print("  ⚠ 找不到dumpbin工具")
            return
            
        # 运行dumpbin
        cmd = [dumpbin_exe, "/dependents", dll_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("  DLL依赖项分析:")
            in_imports = False
            for line in result.stdout.split('\n'):
                if "Section contains the following imports" in line:
                    in_imports = True
                elif in_imports:
                    if line.strip():
                        print(f"    {line.strip()}")
                    else:
                        in_imports = False
    except Exception as e:
        print(f"  ⚠ 依赖分析失败: {e}")


def check_msvcp_dependency():
    """检查MSVCP依赖"""
    print("\n=== MSVCP运行时依赖检查 ===")
    
    # 常见的MSVCP DLL
    msvcp_dlls = [
        "MSVCP140.dll", "MSVCR140.dll", "VCRUNTIME140.dll", "VCRUNTIME140_1.dll",
        "MSVCP120.dll", "MSVCR120.dll",
        "MSVCP110.dll", "MSVCR110.dll"
    ]
    
    # 检查系统目录
    system_dir = os.environ.get("SYSTEMROOT", "C:\Windows") + "\\System32"
    for dll in msvcp_dlls:
        dll_path = os.path.join(system_dir, dll)
        if os.path.exists(dll_path):
            print(f"  ✓ {dll} 存在于系统目录")
        else:
            print(f"  ✗ {dll} 未找到")


def main():
    print("=== libiruvc.dll 深度诊断 ===")
    print(f"Python版本: {platform.python_version()}")
    print(f"系统架构: {platform.architecture()}")
    print(f"当前目录: {os.getcwd()}")
    print(f"系统路径: {os.environ.get('PATH', '')}")
    print()
    
    # 目标DLL
    dll_path = "libiruvc.dll"
    abs_path = os.path.abspath(dll_path)
    
    # 文件检查
    if not os.path.exists(dll_path):
        print(f"错误: 找不到 {dll_path}")
        return
    
    print(f"DLL文件信息:")
    print(f"  路径: {abs_path}")
    print(f"  大小: {os.path.getsize(dll_path) / 1024:.1f} KB")
    
    # 依赖分析
    run_dependency_walker(abs_path)
    check_msvcp_dependency()
    
    # 尝试各种加载方法
    print("\n=== 尝试多种DLL加载方法 ===")
    
    # 方法1: 直接WinDLL
    print("\n1. 直接WinDLL加载:")
    try:
        lib = ctypes.WinDLL(dll_path)
        print(f"  ✓ 成功! 句柄: {lib._handle}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    # 方法2: 绝对路径WinDLL
    print("\n2. 绝对路径WinDLL加载:")
    try:
        lib = ctypes.WinDLL(abs_path)
        print(f"  ✓ 成功! 句柄: {lib._handle}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    # 方法3: CDLL
    print("\n3. CDLL加载:")
    try:
        lib = ctypes.CDLL(abs_path)
        print(f"  ✓ 成功! 句柄: {lib._handle}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    # 方法4: LoadLibraryEx
    print("\n4. LoadLibraryEx加载:")
    try:
        hmod = LoadLibraryEx(abs_path, None, LOAD_WITH_ALTERED_SEARCH_PATH)
        if hmod:
            print(f"  ✓ 成功! 句柄: {hmod}")
            kernel32.FreeLibrary(hmod)
        else:
            error_code = GetLastError()
            print(f"  ✗ 失败! 错误代码: {error_code}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    # 方法5: 设置DLL目录后加载
    print("\n5. 设置DLL目录后加载:")
    try:
        dll_dir = os.path.dirname(abs_path)
        if SetDllDirectory(dll_dir):
            print(f"  ✓ 成功设置DLL目录: {dll_dir}")
            try:
                lib = ctypes.WinDLL(dll_path)
                print(f"  ✓ DLL加载成功! 句柄: {lib._handle}")
            except Exception as e:
                print(f"  ✗ DLL加载失败: {e}")
        else:
            error_code = GetLastError()
            print(f"  ✗ 设置DLL目录失败! 错误代码: {error_code}")
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    # 方法6: 临时添加到系统PATH
    print("\n6. 添加到系统PATH后加载:")
    try:
        dll_dir = os.path.dirname(abs_path)
        old_path = os.environ['PATH']
        os.environ['PATH'] = dll_dir + ';' + old_path
        
        try:
            lib = ctypes.WinDLL('libiruvc.dll')
            print(f"  ✓ 成功! 句柄: {lib._handle}")
        except Exception as e:
            print(f"  ✗ 失败: {e}")
        finally:
            os.environ['PATH'] = old_path  # 恢复PATH
    except Exception as e:
        print(f"  ✗ 失败: {e}")
    
    print("\n=== 诊断完成 ===")


if __name__ == "__main__":
    main()