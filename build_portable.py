import os
import shutil

def build():
    # 1. 定义发布文件夹名称
    dist_name = "SecretDiary_Portable"
    cwd = os.getcwd()
    dist_path = os.path.join(cwd, dist_name)
    
    # 2. 定义必须的文件清单
    required_files = [
        "index.html",
        "detail.html",
        "publish.html",
        "storage.js",
        "diary_data.json",
        "app_server.py",
        "server_windows.ps1",
        "启动秘密日记.bat",
        "启动秘密日记.command"
    ]
    
    print(f"--- 正在开始打包项目 ---")
    
    # 3. 如果已存在发布文件夹，先删除，确保是干净的
    if os.path.exists(dist_path):
        print(f"清理旧的 {dist_name}...")
        shutil.rmtree(dist_path)
    
    os.makedirs(dist_path)
    
    # 4. 拷贝必须的文件
    for file_name in required_files:
        src = os.path.join(cwd, file_name)
        dst = os.path.join(dist_path, file_name)
        
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  [OK] 拷贝文件: {file_name}")
        else:
            print(f"  [!!] 警告: 找不到文件 {file_name}，已跳过")

    # 5. 特殊处理 images 文件夹 (确保它存在但默认清空，或者根据需要调整)
    images_dst = os.path.join(dist_path, "images")
    if not os.path.exists(images_dst):
        os.makedirs(images_dst)
        print(f"  [OK] 创建空图片目录: images/")

    print(f"---------------------------------------")
    print(f"打包完成！请检查文件夹: {dist_name}")
    print(f"你可以直接将这个文件夹压缩发往 Windows 或继续在 Mac 使用。")

if __name__ == "__main__":
    build()
