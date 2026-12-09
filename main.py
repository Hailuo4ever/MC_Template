"""试读 Minecraft Java 版结构模板，或构建和校验完整模板库。"""

import argparse
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

from src.config import DEFAULT_JAR, DEFAULT_OUTPUT
from src.exporter import build, filter_library, verify
from src.extractor import iter_structure_entries
from src.nbt_reader import read_size


def preview(jar_path: Path) -> None:
    with ZipFile(jar_path) as jar:
        entry = next(iter_structure_entries(jar), None)
        if entry is None:
            raise ValueError(f"{jar_path}: 未找到原生结构模板")
        with jar.open(entry) as stream:
            try:
                size = read_size(stream)
            except ValueError as exc:
                raise ValueError(f"{entry}: {exc}") from exc
    print(f"模板：{entry}")
    print(f"尺寸 (x, y, z)：{size}")


def main() -> None:
    jar_arg = argparse.ArgumentParser(add_help=False)
    jar_arg.add_argument("--jar", type=Path, default=argparse.SUPPRESS, help="Minecraft 游戏 JAR")
    parser = argparse.ArgumentParser(description=__doc__, parents=[jar_arg])
    commands = parser.add_subparsers(dest="command")
    builder = commands.add_parser("build", parents=[jar_arg], help="导出全量结构库")
    verifier = commands.add_parser("verify", help="从磁盘独立校验结构库")
    refilter = commands.add_parser("filter", help="从已导出的原始库重建静态候选索引")
    for subparser in (builder, verifier, refilter):
        subparser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="模板库目录")
    args = parser.parse_args()
    jar_path = getattr(args, "jar", DEFAULT_JAR)
    try:
        if args.command == "verify":
            metadata = verify(args.output)
            print(f"校验通过：{metadata['template_count']} 个模板，目录 {args.output}")
        elif args.command == "filter":
            metadata = filter_library(args.output)
            print(f"重筛完成：{metadata['worldgen_template_count']} 个候选模板，目录 {args.output}")
        elif args.command == "build":
            metadata = build(jar_path, args.output)
            print(f"导出完成：{metadata['template_count']} 个模板，目录 {args.output}")
        else:
            preview(jar_path)
    except (OSError, ValueError, BadZipFile, EOFError, ZlibError, RuntimeError) as exc:
        parser.exit(1, f"{args.command or '试读'} 失败：{exc}\n")


if __name__ == "__main__":
    main()
