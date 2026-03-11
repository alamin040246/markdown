import base64
import os
from pathlib import Path
from typing import Optional


def guess_mime_type(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if ext == ".png":
        return "image/png"
    if ext == ".gif":
        return "image/gif"
    if ext == ".webp":
        return "image/webp"
    # Fallback
    return "application/octet-stream"


def image_file_to_data_uri(image_path: Path) -> Optional[str]:
    if not image_path.is_file():
        return None

    mime = guess_mime_type(image_path.name)
    with image_path.open("rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def replace_markdown_images_with_base64(md_path: Path, out_path: Optional[Path] = None) -> None:
    """
    Find lines like:
        ![](_page_1_Picture_0.jpeg)
    and replace them with:
        ![](data:image/jpeg;base64,....)
    using images relative to the markdown file directory.
    """
    if not md_path.is_file():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")

    md_dir = md_path.parent

    with md_path.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []

    for line in lines:
        stripped = line.strip()

        # Match the simple pattern used in your file: ![](filename.ext)
        if stripped.startswith("![") and "](" in stripped and stripped.endswith(")"):
            # Very simple parse: ![alt](path)
            try:
                before_path, rest = stripped.split("](", 1)
                path_in_md = rest[:-1]  # drop trailing ')'
            except ValueError:
                new_lines.append(line)
                continue

            # Skip if already data URI
            if path_in_md.startswith("data:"):
                new_lines.append(line)
                continue

            image_path = (md_dir / path_in_md).resolve()
            data_uri = image_file_to_data_uri(image_path)

            if data_uri is None:
                # If image not found, keep original line
                new_lines.append(line)
                continue

            new_line = f"{before_path}]({data_uri})\n"
            new_lines.append(new_line)
        else:
            new_lines.append(line)

    target = out_path if out_path is not None else md_path
    with target.open("w", encoding="utf-8") as f:
        f.writelines(new_lines)


def main() -> None:
    # Input markdown file
    md_relative = os.path.join("output", "sample1", "sample1.md")
    md_path = Path(md_relative).resolve()

    # Output markdown file (different file so original is preserved)
    out_relative = os.path.join("output", "sample1", "sample1_base64.md")
    out_path = Path(out_relative).resolve()

    replace_markdown_images_with_base64(md_path, out_path=out_path)
    print(f"Updated markdown with base64 images: {out_path}")


if __name__ == "__main__":
    main()

