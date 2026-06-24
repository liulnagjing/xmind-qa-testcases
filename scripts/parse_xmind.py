#!/usr/bin/env python3
"""解析 .xmind 文件，输出缩进式节点树（纯文本），供测试用例设计参考。

用法:
    python3 parse_xmind.py /path/to/file.xmind

支持新版 (content.json) 与旧版 (content.xml) 两种 XMind 格式。
"""
import json
import sys
import zipfile
import xml.etree.ElementTree as ET


def render_json_topic(topic, depth, lines):
    title = (topic.get("title") or "").replace("\n", " / ").strip()
    if title:
        lines.append("  " * depth + "- " + title)
    children = topic.get("children", {}) or {}
    for attached in children.get("attached", []) or []:
        render_json_topic(attached, depth + 1, lines)


def parse_content_json(raw):
    data = json.loads(raw)
    sheets = data if isinstance(data, list) else [data]
    blocks = []
    for sheet in sheets:
        root = sheet.get("rootTopic")
        if not root:
            continue
        lines = []
        render_json_topic(root, 0, lines)
        sheet_name = sheet.get("title") or "Sheet"
        blocks.append(f"# 画布: {sheet_name}\n" + "\n".join(lines))
    return "\n\n".join(blocks)


def strip_ns(tag):
    return tag.split("}", 1)[-1] if "}" in tag else tag


def render_xml_topic(topic, depth, lines):
    title = ""
    for child in topic:
        if strip_ns(child.tag) == "title":
            title = (child.text or "").strip()
            break
    if title:
        lines.append("  " * depth + "- " + title)
    for child in topic:
        if strip_ns(child.tag) == "children":
            for topics in child:
                if strip_ns(topics.tag) == "topics":
                    for sub in topics:
                        if strip_ns(sub.tag) == "topic":
                            render_xml_topic(sub, depth + 1, lines)


def parse_content_xml(raw):
    root = ET.fromstring(raw)
    lines = []
    for elem in root.iter():
        if strip_ns(elem.tag) == "topic":
            render_xml_topic(elem, 0, lines)
            break
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        sys.exit("用法: python3 parse_xmind.py /path/to/file.xmind")
    path = sys.argv[1]
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        if "content.json" in names:
            print(parse_content_json(zf.read("content.json").decode("utf-8")))
        elif "content.xml" in names:
            print(parse_content_xml(zf.read("content.xml").decode("utf-8")))
        else:
            sys.exit(f"无法识别的 XMind 结构，压缩包内容: {names}")


if __name__ == "__main__":
    main()
