import json
import os
import requests
import time
import urllib3
from urllib.parse import urlparse

# Suppress InsecureRequestWarning
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def download_images_and_update_json(json_path='diary_data.json', images_dir='images'):
    """
    读取 diary_data.json，下载其中的图片到本地 images 目录，
    并更新 json 中的图片链接为本地相对路径。
    支持多域名尝试：
    1. www.tideswing.fun
    2. cdn.tideswing.fun
    3. cdn-back.tideswing.fun
    """
    
    # 域名列表
    DOMAINS = [
        'https://www.tideswing.fun',
        'https://cdn.tideswing.fun',
        'https://cdn-back.tideswing.fun'
    ]
    
    # 创建图片目录
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        print(f"Created directory: {images_dir}")
    
    # 读取 JSON 数据
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            entries = json.load(f)
    except FileNotFoundError:
        print(f"File not found: {json_path}")
        return
    
    print(f"Loaded {len(entries)} entries. Starting image download...")
    
    # 模拟 App 的 User-Agent
    headers = {
        'User-Agent': 'ke hua/1.13.3 (iPhone; iOS 26.2; AppStore)',
        'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
        'Referer': 'https://www.tideswing.fun/'
    }
    
    total_images = 0
    downloaded_images = 0
    failed_images = 0
    skipped_images = 0
    fixed_images = 0
    
    for entry in entries:
        if not entry.get('images'):
            continue
            
        local_image_paths = []
        for img_url in entry['images']:
            total_images += 1
            
            # 提取文件名
            # 如果是本地路径，提取文件名并重新构造远程 URL
            filename = os.path.basename(img_url)
            
            # 本地保存路径
            local_path = os.path.join(images_dir, filename)
            
            # 检查文件是否已存在且大小正常
            should_download = True
            if os.path.exists(local_path):
                file_size = os.path.getsize(local_path)
                if file_size > 3072:  # 大于 3KB 认为是正常图片
                    local_image_paths.append(f"./{images_dir}/{filename}")
                    skipped_images += 1
                    should_download = False
                else:
                    print(f"Found invalid small file: {filename} ({file_size} bytes). Re-downloading...")
            
            if should_download:
                success = False
                # 尝试所有域名
                for domain in DOMAINS:
                    try:
                        download_url = f"{domain}/images/{filename}"
                        print(f"Trying: {download_url} -> {local_path}")
                        
                        response = requests.get(download_url, headers=headers, timeout=10, verify=False)
                        
                        # 检查状态码和内容类型
                        content_type = response.headers.get('Content-Type', '')
                        if response.status_code == 200 and 'image' in content_type:
                            with open(local_path, 'wb') as f:
                                f.write(response.content)
                            
                            # 双重检查下载后的文件大小
                            if os.path.getsize(local_path) > 3072:
                                local_image_paths.append(f"./{images_dir}/{filename}")
                                downloaded_images += 1
                                if os.path.exists(local_path): # 之前存在但很小
                                    fixed_images += 1
                                success = True
                                print(f"Successfully downloaded from {domain}")
                                time.sleep(0.1)
                                break
                            else:
                                print(f"Downloaded file too small from {domain}, trying next...")
                        else:
                            print(f"Failed {domain}: Status {response.status_code}, Type {content_type}")
                            
                    except Exception as e:
                        print(f"Error connecting to {domain}: {str(e)}")
                
                if not success:
                    print(f"All domains failed for {filename}")
                    # 如果所有尝试都失败，保留原来的链接（无论是远程还是本地）
                    local_image_paths.append(img_url)
                    failed_images += 1
        
        # 更新 entry 中的图片路径
        entry['images'] = local_image_paths
        
    # 保存更新后的 JSON
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
        
    print("-" * 30)
    print(f"Process completed.")
    print(f"Total images found: {total_images}")
    print(f"Downloaded/Fixed: {downloaded_images}")
    print(f"Skipped (valid exists): {skipped_images}")
    print(f"Failed: {failed_images}")
    print(f"Updated {json_path} with local paths.")

if __name__ == "__main__":
    download_images_and_update_json()
