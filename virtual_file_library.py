#!/usr/bin/env python3
import os
import sys
import shutil
from pathlib import Path

def is_symlink(path):
    return os.path.islink(path)

def process_paths(txt_file, work_dir, virtual_dir):
    work_dir = os.path.abspath(work_dir)
    virtual_dir = os.path.abspath(virtual_dir)
    
    if not os.path.exists(virtual_dir):
        os.makedirs(virtual_dir)
    
    with open(txt_file, 'r') as f:
        paths = [line.strip() for line in f if line.strip()]
    
    for path in paths:
        path = os.path.abspath(path)
        
        if not path.startswith(work_dir):
            continue
        
        rel_path = os.path.relpath(path, work_dir)
        virtual_path = os.path.join(virtual_dir, rel_path)
        
        parts = rel_path.split(os.sep)
        current_virtual_path = virtual_dir
        
        skip = False
        for i, part in enumerate(parts):
            current_virtual_path = os.path.join(current_virtual_path, part)
            
            if is_symlink(current_virtual_path):
                skip = True
                break
            
            if i == len(parts) - 1:
                if os.path.exists(current_virtual_path):
                    if os.path.isdir(current_virtual_path) and not is_symlink(current_virtual_path):
                        shutil.rmtree(current_virtual_path)
                    else:
                        os.remove(current_virtual_path)
                
                os.symlink(path, current_virtual_path)
            else:
                if not os.path.exists(current_virtual_path):
                    os.makedirs(current_virtual_path)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python virtual_file_library.py <txt_file> [work_dir] [virtual_dir]")
        sys.exit(1)
    
    txt_file = sys.argv[1]
    work_dir = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
    virtual_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.getcwd(), "虚拟文件库")
    
    process_paths(txt_file, work_dir, virtual_dir)