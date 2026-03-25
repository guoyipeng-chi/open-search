#!/usr/bin/env python3
import os
import sys
import shutil
from pathlib import Path

def is_symlink(path):
    return os.path.islink(path)

def create_auto_links(real_dir, virtual_dir, auto_link_extensions):
    if not os.path.isdir(real_dir):
        return
    
    if not os.path.exists(virtual_dir):
        os.makedirs(virtual_dir)
    
    for item in os.listdir(real_dir):
        item_path = os.path.join(real_dir, item)
        virtual_item_path = os.path.join(virtual_dir, item)
        
        if os.path.isfile(item_path) and not is_symlink(item_path):
            for ext in auto_link_extensions:
                if item.endswith(ext):
                    if os.path.exists(virtual_item_path):
                        if os.path.isdir(virtual_item_path) and not is_symlink(virtual_item_path):
                            shutil.rmtree(virtual_item_path)
                        else:
                            os.remove(virtual_item_path)
                    os.symlink(item_path, virtual_item_path)
                    break

def process_paths(txt_file, work_dir, virtual_dir, auto_link_extensions=None):
    work_dir = os.path.abspath(work_dir)
    virtual_dir = os.path.abspath(virtual_dir)
    
    if auto_link_extensions is None:
        auto_link_extensions = ['.sh', '.txt']
    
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
        current_real_path = work_dir
        
        skip = False
        for i, part in enumerate(parts):
            current_virtual_path = os.path.join(current_virtual_path, part)
            current_real_path = os.path.join(current_real_path, part)
            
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
                
                create_auto_links(current_real_path, current_virtual_path, auto_link_extensions)
            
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
                
                if os.path.isdir(current_real_path):
                    for item in os.listdir(current_real_path):
                        item_path = os.path.join(current_real_path, item)
                        if os.path.isfile(item_path) and not is_symlink(item_path):
                            for ext in auto_link_extensions:
                                if item.endswith(ext):
                                    virtual_item_path = os.path.join(current_virtual_path, item)
                                    if os.path.exists(virtual_item_path):
                                        if os.path.isdir(virtual_item_path) and not is_symlink(virtual_item_path):
                                            shutil.rmtree(virtual_item_path)
                                        else:
                                            os.remove(virtual_item_path)
                                    os.symlink(item_path, virtual_item_path)
                                    break

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python virtual_file_library.py <txt_file> [work_dir] [virtual_dir] [ext1,ext2,...]")
        sys.exit(1)
    
    txt_file = sys.argv[1]
    work_dir = sys.argv[2] if len(sys.argv) > 2 else os.getcwd()
    virtual_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.getcwd(), "virtual_repo")
    auto_link_extensions = sys.argv[4].split(',') if len(sys.argv) > 4 else None
    
    process_paths(txt_file, work_dir, virtual_dir, auto_link_extensions)