from pathlib import Path


def filesize(directory: Path) -> int:
    if not directory.is_dir():
        raise ValueError(f"{directory} is not a directory")
    total_size = 0
    for file in directory.rglob("*"):
        if file.is_file():
            size = file.stat().st_size
            total_size += size
            print(f"File:\t\t{size / 1024:.2f} KB\t\t{file!s}")
    print(f"Summary:\t{total_size / 1024:.2f} KB")
    return total_size
