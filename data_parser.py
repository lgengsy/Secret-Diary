import os
import json
import re
from datetime import datetime
from typing import List, Dict, Any

def parse_proxyman_files(directory: str) -> List[Dict[str, Any]]:
    """
    Parse Proxyman request/response files to extract diary entries.
    
    Args:
        directory: Path to the directory containing Proxyman files
        
    Returns:
        List of diary entries sorted by date (newest first)
    """
    entries = []
    
    # Get all response files
    response_files = [f for f in os.listdir(directory) if 'Response - www.tideswing.fun_v1_api_activities' in f and f.endswith('.txt')]
    
    for response_file in response_files:
        file_path = os.path.join(directory, response_file)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                # Extract entries from the list
                if 'result' in data and 'list' in data['result']:
                    for item in data['result']['list']:
                        entry = {
                            'id': item.get('id'),
                            'text': item.get('activitiesText', ''),
                            'date': item.get('createTime', ''),
                            'images': [],
                            'thumbs_up': item.get('thumbsUpCount', 0),
                            'comments': item.get('commentCount', 0)
                        }
                        
                        # Process images if they exist
                        video = item.get('video') or {}
                        if item.get('activitiesImages'):
                            base_cdn = ''
                            if video.get('imageCdn'):
                                base_cdn = video['imageCdn']
                            elif video.get('cdn'):
                                base_cdn = video['cdn']
                            
                            # Fallback to default domain if CDN is empty
                            if not base_cdn:
                                base_cdn = 'https://www.tideswing.fun'
                            
                            for img_path in item['activitiesImages']:
                                if img_path:
                                    # Construct full image URL
                                    if img_path.startswith('/'):
                                        entry['images'].append(base_cdn + img_path)
                                    else:
                                        entry['images'].append(base_cdn + '/' + img_path)
                        
                        # Also check for video thumbnail
                        if video.get('imagePath'):
                            image_path = video['imagePath']
                            cdn = video.get('imageCdn', '')
                            if not cdn:
                                cdn = 'https://www.tideswing.fun'
                                
                            if image_path:
                                if image_path.startswith('/'):
                                    entry['images'].append(cdn + image_path)
                                else:
                                    entry['images'].append(cdn + '/' + image_path)
                        
                        entries.append(entry)
        except Exception as e:
            print(f"Error processing {response_file}: {str(e)}")
            continue
    
    # Sort entries by date (newest first)
    def parse_date(date_str):
        try:
            return datetime.strptime(date_str, '%Y-%m-%d %H:%M')
        except:
            return datetime.min
    
    entries.sort(key=lambda x: parse_date(x['date']), reverse=True)
    return entries

def save_entries_to_json(entries: List[Dict[str, Any]], output_file: str):
    """Save entries to a JSON file."""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    # Parse the diary entries
    entries = parse_proxyman_files('./proxyman_reqst')
    
    # Save to JSON file
    save_entries_to_json(entries, './diary_data.json')
    
    print(f"Parsed {len(entries)} diary entries and saved to diary_data.json")