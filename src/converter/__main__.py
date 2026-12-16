"""Convert a local outline to a new PowerPoint file without starting a GUI."""

import argparse
from contextlib import suppress
from io import BytesIO
from pathlib import Path

from .converter import MarkdownToPptConverter


def write_new(output, data):
    # Only remove a partial file if this call created it. An existing deck
    # makes open('xb') fail before any cleanup can run.
    target = output.open('xb')
    try:
        with target:
            if target.write(data) != len(data):
                raise OSError('Incomplete presentation write')
    except BaseException:
        with suppress(OSError):
            output.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="UTF-8 Markdown file (no remote images)")
    parser.add_argument("-o", "--output", type=Path, help="new .pptx file (default: next to the input)")
    args = parser.parse_args()
    try:
        output = args.output or args.source.with_suffix(".pptx")
        if output.suffix.lower() != ".pptx":
            parser.error("output must have a .pptx extension")
        converter = MarkdownToPptConverter(args.source, output, mode=1)
        deck = converter.build_presentation(allow_remote_images=False)
        # Serialize first, then create exclusively: a failed render or a name
        # collision must not truncate a previous presentation.
        with BytesIO() as data:
            deck.save(data)
            output.parent.mkdir(parents=True, exist_ok=True)
            write_new(output, data.getbuffer())
    except FileExistsError as exc:
        parser.error(f"path already exists: {exc.filename}; choose another -o path")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Saved {len(deck.slides)} slides to {output}")


if __name__ == "__main__":
    main()
