#!/bin/bash
cd "$(dirname "$0")"
echo "---------------------------------------"
echo "   秘密日记 Mac 启动器正在运行..."
echo "---------------------------------------"
# 自动打开浏览器
open "http://localhost:8000/index.html"
# 启动后台
python3 app_server.py
