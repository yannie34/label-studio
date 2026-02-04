import os
import json
import xml.etree.ElementTree as ET

# =========================
# 配置区
# =========================

XML_DIR = "data/xml"
IMAGE_DIR = "data/images"

GITHUB_RAW_BASE = (
    "https://raw.githubusercontent.com/"
    "yannie34/label-studio/main/"
)

OUTPUT_JSON = "label_studio_tasks.json"


# =========================
# XML 解析函数
# =========================

def parse_xml(xml_path):
    """
    解析单个 XML，返回：
    - text: 用于 Text 标注的全文
    - image: 对应图片的 GitHub raw URL（若无则 None）
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    texts = []

    # 示例：你可以根据真实 XML 结构微调
    for elem in root.iter():
        if elem.text and elem.text.strip():
            texts.append(elem.text.strip())

    full_text = "\n".join(texts)

    # 假设 XML 中有 <image>img001.jpg</image>
    image_elem = root.find(".//image")
    image_url = None

    if image_elem is not None and image_elem.text:
        image_filename = image_elem.text.strip()
        image_url = GITHUB_RAW_BASE + IMAGE_DIR + "/" + image_filename

    return full_text, image_url


# =========================
# 构建 Label Studio task
# =========================

def build_task(task_id, text, image_url):
    """
    构建单条 Label Studio task
    """
    data = {
        "text": text
    }

    if image_url:
        data["image"] = image_url

    return {
        "id": task_id,
        "data": data
    }


# =========================
# 主流程
# =========================

def main():
    tasks = []
    task_id = 1

    for filename in sorted(os.listdir(XML_DIR)):
        if not filename.endswith(".xml"):
            continue

        xml_path = os.path.join(XML_DIR, filename)
        text, image_url = parse_xml(xml_path)

        if not text:
            print(f"⚠️ 跳过空文本：{filename}")
            continue

        task = build_task(task_id, text, image_url)
        tasks.append(task)
        task_id += 1

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

    print(f"✅ 已生成 {len(tasks)} 条任务：{OUTPUT_JSON}")


if __name__ == "__main__":
    main()
