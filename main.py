import re
import csv
from bs4 import BeautifulSoup

def extract_posts_from_html(html_file_path, csv_file_path):
    """从HTML文件中提取帖子数据并保存为CSV"""
    
    # 读取HTML文件
    with open(html_file_path, 'r', encoding='utf-8') as file:
        html_content = file.read()
    
    # 使用BeautifulSoup解析HTML
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 查找所有帖子项
    posts = soup.find_all('div', class_='gallery-topic-item')
    
    # 准备CSV数据
    csv_data = []
    csv_headers = ['作者', '创作时间', '回应数', '点赞数', '帖子URL', '帖子内容']
    
    for post in posts:
        try:
            # 提取作者
            author_elem = post.find('a', class_='author')
            author = author_elem.text.strip() if author_elem else ''
            
            # 提取创作时间
            time_elem = post.find('time', class_='time')
            if time_elem:
                time_link = time_elem.find('a')
                create_time = time_link.text.strip() if time_link else ''
            else:
                create_time = ''
            
            # 提取帖子URL
            post_url = ''
            if time_elem and time_elem.find('a'):
                post_url = time_elem.find('a').get('href', '')
            
            # 提取回应数
            comments_elem = post.find('a', class_='comments-count')
            comments_count = '0'
            if comments_elem:
                # 使用正则表达式提取数字
                comments_text = comments_elem.get_text()
                comments_match = re.search(r'(\d+)', comments_text)
                if comments_match:
                    comments_count = comments_match.group(1)
            
            # 提取点赞数
            likes_elem = post.find('a', class_=['btn', 'status-up']) or post.find('a', class_=['btn', 'groupTopic-up'])
            likes_count = '0'
            if likes_elem:
                likes_span = likes_elem.find('span')
                if likes_span:
                    likes_count = likes_span.text.strip()
            
            # 提取帖子内容
            content = ''
            view_link = ''
            # 尝试从status-full获取完整内容
            content_elem = post.find('pre', class_='status-full')
            if content_elem:
                content = content_elem.get_text().strip()
            else:
                # 如果没有完整内容，从preview获取
                content_elem = post.find('pre', class_='status-preview') or post.find('pre', class_='groupTopic-preview-content')
                if content_elem:
                    content = content_elem.get_text().strip()
                    # 获取查看链接
                    if time_elem and time_elem.find('a'):
                        view_link = post_url
                    # 移除"(展开)"等标记，但保留链接信息
                    content = re.sub(r'\.\.\.(.*?)\(展开\)', '', content)
                    content = re.sub(r'\.\.\.(.*?)\(查看\)', '', content)
            
            # 清理内容中的多余空白
            content = re.sub(r'\s+', ' ', content).strip()
            
            # 如果没有文字内容，显示"此帖只有图片"
            if not content:
                content = "此帖只有图片"
            # 如果有查看链接且内容不完整，添加查看链接信息
            elif view_link and '...' in content:
                content += f" [查看完整内容: {view_link}]"
            
            # 只添加有效的帖子数据
            if author and create_time:
                csv_data.append([
                    author,
                    create_time,
                    comments_count,
                    likes_count,
                    post_url,
                    content
                ])
                
        except Exception as e:
            print(f"处理帖子时出错: {e}")
            continue
    
    # 写入CSV文件
    with open(csv_file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(csv_headers)
        writer.writerows(csv_data)
    
    print(f"成功提取 {len(csv_data)} 条帖子数据，已保存到 {csv_file_path}")
    return len(csv_data)

if __name__ == "__main__":
    # 设置文件路径
    html_file = "text.html"
    csv_file = "posts_data.csv"
    
    # 执行提取
    try:
        count = extract_posts_from_html(html_file, csv_file)
        print(f"数据提取完成！共提取 {count} 条记录。")
    except Exception as e:
        print(f"程序执行出错: {e}")