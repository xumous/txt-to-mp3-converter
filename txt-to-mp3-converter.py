import asyncio
from pathlib import Path

import edge_tts

# ================= 语音配置选项 =================
# 格式： (编号, 语音代码, 描述)
VOICE_OPTIONS = [
    ("1", "zh-CN-YunxiNeural", "云希 - 男声，青年，朝气"),
    ("2", "zh-CN-YunyangNeural", "云扬 - 男声，青年，浑厚"),
    ("3", "zh-CN-XiaoxiaoNeural", "晓晓 - 女声，青年，亲切"),
    ("4", "zh-CN-XiaoyiNeural", "晓伊 - 女声，青年，自然"),
    ("5", "zh-CN-YunjianNeural", "云健 - 男声，青年，明亮"),
    ("6", "zh-CN-XiaohanNeural", "晓涵 - 女声，青年，温润"),
    ("7", "zh-CN-YunyeNeural", "云野 - 男声，青年，阳光"),
    ("8", "zh-CN-XiaochenNeural", "晓辰 - 女声，少年，活泼"),
    ("9", "zh-CN-YunhaoNeural", "云昊 - 男声，青年，沉稳"),
]

# 默认语音（云希）
DEFAULT_VOICE = "zh-CN-YunxiNeural"

# 当前使用的语音，默认先设为默认值
CURRENT_VOICE = DEFAULT_VOICE


# ================= 辅助函数 =================

def select_voice():
    """交互式语音选择，返回选中的语音代码（字符串）"""
    print("\n--- 语音选择 ---")
    print("0. 使用默认语音 (zh-CN-YunxiNeural - 云希)")
    for num, code, desc in VOICE_OPTIONS:
        print(f"{num}. {desc} ({code})")
    print("直接回车则使用默认语音")

    choice = input("请输入编号 (0-9，默认0): ").strip()

    if choice == "" or choice == "0":
        print(f"已选择默认语音: {DEFAULT_VOICE}")
        return DEFAULT_VOICE

    # 查找用户输入的编号
    for num, code, _ in VOICE_OPTIONS:
        if choice == num:
            print(f"已选择语音: {code}")
            return code

    print(f"无效编号，将使用默认语音: {DEFAULT_VOICE}")
    return DEFAULT_VOICE


def get_all_txt_files(input_path: str) -> list:
    """获取输入路径下所有TXT文件（支持文件夹递归）"""
    input_path = Path(input_path)
    if not input_path.exists():
        print("错误: 路径不存在")
        return []

    if input_path.is_file():
        if input_path.suffix.lower() == ".txt":
            return [str(input_path)]
        else:
            print("错误: 输入的不是TXT文件")
            return []
    elif input_path.is_dir():
        return [str(p) for p in input_path.rglob("*.txt")]
    else:
        print("错误: 无效的路径类型")
        return []


async def text_to_speech(txt_file: str, voice: str):
    """将单个TXT文件转换为同名的MP3音频文件（edge-tts原生输出）"""
    # 1. 读取文本
    try:
        with open(txt_file, "r", encoding="utf-8") as f:
            text = f.read()
    except Exception as e:
        print(f"读取文件 {txt_file} 失败: {e}")
        return

    # 2. 直接生成MP3文件
    output_mp3 = Path(txt_file).with_suffix(".mp3")
    try:
        tts = edge_tts.Communicate(text=text, voice=voice)
        await tts.save(str(output_mp3))
        print(f"成功生成: {output_mp3}")
    except Exception as e:
        print(f"生成语音失败 {txt_file}: {e}")


async def main_loop():
    """主循环：持续接收用户输入并处理"""
    print("=== TXT 转音频工具 ===")
    print("支持：单个TXT文件 / 文件夹（含子文件夹）")
    print("输出：同位置同名MP3文件（edge-tts原生音频格式）\n")

    while True:
        input_path = input("请输入绝对路径（输入q退出）: ").strip()
        if input_path.lower() == "q":
            print("退出程序")
            break

        # 语音选择（每次输入路径后均可重新选择）
        voice = select_voice()

        txt_files = get_all_txt_files(input_path)
        if not txt_files:
            continue

        print(f"\n找到 {len(txt_files)} 个TXT文件，开始处理...")
        for txt_file in txt_files:
            print(f"\n处理中: {txt_file}")
            await text_to_speech(txt_file, voice)

        print("\n所有文件处理完成！\n")


if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n程序被中断，退出")
