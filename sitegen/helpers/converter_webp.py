from pathlib import Path

from PIL import Image

SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}


def convert_image(file: Path, output_dir: Path, quality: int = 85) -> None:
    with Image.open(file) as image:
        output_file = output_dir / f"{file.stem}.webp"

        if image.mode not in ("RGB", "RGBA"):
            if "transparency" in image.info:
                image_mode = "RGBA"
            else:
                image_mode = "RGB"

            c_image = image.convert(image_mode)
            c_image.save(output_file, "WEBP", quality=quality, method=6)
        else:
            image.save(output_file, "WEBP", quality=quality, method=6)

    original_size = file.stat().st_size
    converted_size = output_file.stat().st_size

    reduction = (1 - converted_size / original_size) * 100 if original_size else 0

    print(f"{file.name:<30}{original_size / 1024:>10.2f} KB{converted_size / 1024:>12.2f} KB{reduction:>10.1f}%")


def convert_directory(directory: Path, quality: int = 85) -> None:
    if not directory.is_dir():
        raise ValueError(f"{directory} is not a directory")

    files = []
    for file in directory.iterdir():
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS:
            files.append(file)

    print(f"{'File':<30}{'Original':>10}{'WebP':>12}{'Saved':>10}")
    print("-" * 62)

    output_dir = directory / "webp"
    output_dir.mkdir(exist_ok=True)
    for file in files:
        convert_image(file, output_dir, quality)

    print("-" * 62)
    print(f"Converted: {len(files)} files")
    print(f"Output: {output_dir}")
