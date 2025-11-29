import mimetypes
from pathlib import Path
from typing import Any, List

from openpyxl import load_workbook
from google import genai
from google.genai import types

API_KEY = "AIzaSyA1EKVShfTzNHUO7GixRPKE06Y8T9bu2-s"
MODEL = "gemini-2.5-flash-image"


def require_api_key() -> str:
    if not API_KEY:
        raise RuntimeError("请在 main.py 中填入有效的 Gemini API Key（当前为空）")
    return API_KEY


def load_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def load_excel_as_text(path: str) -> str:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"未找到文件: {path}")
    wb = load_workbook(p, read_only=True, data_only=True)
    lines: List[str] = []
    for sheet in wb.worksheets:
        lines.append(f"[{sheet.title}]")
        for row in sheet.iter_rows(values_only=True):
            values = ["" if v is None else str(v) for v in row]
            lines.append("\t".join(values))
        lines.append("")
    return "\n".join(lines).strip()


def load_file_part(path: str) -> types.Part:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"未找到文件: {path}")
    mime, _ = mimetypes.guess_type(p.name)
    return types.Part.from_bytes(
        data=p.read_bytes(), mime_type=mime or "application/octet-stream"
    )


# def chat(client: genai.Client, contents: List[Any], system_instruction: List[Any]) -> str:
#     response = client.models.generate_content(
#         model=MODEL_TEXT,
#         config=types.GenerateContentConfig(
#             system_instruction=system_instruction
#         ),
#         contents=contents)
#     return response.text



def main() -> None:
    client = genai.Client(api_key=require_api_key())

    role_prompt = load_text("角色定位.txt")
    pairing_knowledge = load_text("纹样搭配知识库输入.txt")
    rule_sheet_text = load_excel_as_text("纹样寓意适配规则.xlsx")
    # rule_sheet_text = client.files.upload(file="纹样寓意适配规则.xlsx")
    analysis_prompt = load_text("分析主体与推荐纹样指令.txt")
    design_prompt = load_text("生成设计指令.txt")
    iterate_prompt = load_text("迭代优化指令.txt")

    print("已加载角色与知识库，等待输入图片路径（示例：C:\\path\\image.png 或 ./sample.jpg）")
    image_path = input("请输入图片路径：").strip()
    if not image_path:
        print("未提供图片，流程结束。")
        return

    # image_part = load_file_part(image_path)
    image_part = client.files.upload(file=image_path)

    system_instruction:List[Any] = [
        role_prompt,
        pairing_knowledge,
        rule_sheet_text
    ]

    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            response_modalities=['TEXT', 'IMAGE'],
            tools=[{"google_search": {}}],
            system_instruction=system_instruction
        )
    )

    analysis_contents: List[Any] = [
        "分析与推荐指令：\n" + analysis_prompt,
        image_part,
    ]
    # analysis_reply = chat(client, analysis_contents,system_instruction)
    analysis_reply = chat.send_message(analysis_contents)
    for part in analysis_reply.parts:
        if part.text is not None:
            print("\nGemini 推荐方案：\n")
            print(part.text)
        elif image := part.as_image():
            print("\n图片保存为：photosynthesis.png\n")
            image.save("photosynthesis.png")

    selection = input("\n请输入选中的方案编号或描述（留空退出）：").strip()
    if not selection:
        print("未选择方案，流程结束。")
        return

    design_contents: List[Any] = [
        # "角色定位：\n" + role_prompt,
        # "纹样搭配知识库：\n" + pairing_knowledge,
        # "纹样寓意适配规则：\n" + rule_sheet_text,
        # "上一轮推荐摘要：\n" + analysis_reply,
        f"用户选择的方案：\n{selection}",
        "生成设计指令：\n" + design_prompt,
    ]
    design_reply = chat.send_message(design_contents)
    for part in design_reply.parts:
        if part.text is not None:
            print("\nGemini 生成方案：\n")
            print(part.text)
        elif image := part.as_image():
            print("\n图片保存为：photosynthesis.png\n")
            image.save("photosynthesis.png")

    while True:
        refine = input("\n如需微调生成结果，请输入具体要求（直接回车跳过）：").strip()
        if not refine:
            break
        iterate_contents: List[Any] = [
            # "角色定位：\n" + role_prompt,
            # "纹样搭配知识库：\n" + pairing_knowledge,
            # "纹样寓意适配规则：\n" + rule_sheet_text,
            # "当前生成指令：\n" + design_reply,
            "用户微调要求：\n" + refine,
            "迭代优化指令：\n" + iterate_prompt,
        ]
        iterate_reply = chat.send_message(iterate_contents)
        for part in iterate_reply.parts:
            if part.text is not None:
                print("\nGemini 微调后的结果：\n")
                print(part.text)
            elif image := part.as_image():
                print("\n图片保存为：photosynthesis.png\n")
                image.save("photosynthesis.png")

    print("\n流程完成。")


if __name__ == "__main__":
    main()
