"""Exercise the public examples, real PPTX archives and offline command."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from src.converter.converter import MarkdownToPptConverter
from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]


class ConversionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.work)
        block = patch('src.converter.converter.download_image', side_effect=AssertionError('unexpected request'))
        self.download = block.start()
        self.addCleanup(block.stop)

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, '-m', 'src.converter', *map(str, args)], cwd=ROOT,
            encoding='utf-8', capture_output=True, timeout=20, env=dict(os.environ, PYTHONUTF8='1'),
        )

    def test_readme_api_bare_name_and_repeated_file_read(self):
        src = ROOT / 'example/example.md'
        converter = MarkdownToPptConverter(src, 'example.pptx', mode=1)
        for _ in range(2):
            converter.convert()
            self.assertEqual(converter.md_content, src)
            slides = Presentation('example.pptx').slides
            self.assertEqual(len(slides), 8)
            self.assertEqual(slides[0].shapes.title.text, 'Artificial Intelligence: An Overview')
            self.assertEqual(slides[-1].shapes.title.text, 'Future Directions')

    def test_inline_markdown_and_nested_output(self):
        output = self.work / 'folder with spaces' / 'demo.pptx'
        MarkdownToPptConverter('# Intro\n---\n## List\n- **item**', output).convert()
        slides = Presentation(str(output)).slides
        self.assertEqual(len(slides), 2)
        self.assertEqual(slides[1].shapes.title.text, 'List')
        self.assertEqual(slides[1].placeholders[1].text.strip(), 'item')

    def test_missing_input_does_not_replace_an_existing_deck(self):
        output = self.work / 'previous.pptx'
        output.write_bytes(b'previous')
        with self.assertRaises(FileNotFoundError):
            MarkdownToPptConverter('missing.md', output, mode=1).convert()
        self.assertEqual(output.read_bytes(), b'previous')

    def test_output_directory_failure_is_reported(self):
        Path('file').write_text('existing')
        with self.assertRaises(OSError):
            MarkdownToPptConverter('# Example', 'file/demo.pptx').convert()

    def test_cli_chinese_example(self):
        target = self.work / '簡報' / 'example.pptx'
        result = self.cli('example/example-zh.md', '-o', target)
        self.assertEqual(result.returncode, 0, result.stderr)
        slides = Presentation(str(target)).slides
        self.assertEqual(len(slides), 7)
        self.assertEqual(slides[0].shapes.title.text, 'Stable Diffusion 簡介')

    def test_cli_default_output_and_no_overwrite(self):
        source = self.work / 'notes.md'
        source.write_text('# First', encoding='utf-8-sig')
        result = self.cli(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        target = source.with_suffix('.pptx')
        self.assertEqual(Presentation(str(target)).slides[0].shapes.title.text, 'First')
        original = target.read_bytes()
        source.write_text('# Second')
        self.assertNotEqual(self.cli(source).returncode, 0)
        self.assertEqual(target.read_bytes(), original)

    def test_invalid_cli_paths_and_empty_input(self):
        src = self.work / 'outline.md'
        self.assertNotEqual(self.cli(src).returncode, 0)
        src.write_text('---\n---')
        self.assertNotEqual(self.cli(src).returncode, 0)
        self.assertFalse(src.with_suffix('.pptx').exists())
        src.write_text('# OK')
        self.assertNotEqual(self.cli(src, '-o', src).returncode, 0)
        self.assertEqual(src.read_text(), '# OK')

    def test_write_failure_removes_partial_cli_output(self):
        from src.converter.__main__ import write_new

        output = self.work / 'new.pptx'
        stream = Mock()
        stream.write.side_effect = OSError('disk full')
        stream.__enter__ = Mock(return_value=stream)
        stream.__exit__ = Mock(return_value=False)
        output.touch()
        with patch.object(Path, 'open', return_value=stream), self.assertRaisesRegex(OSError, 'disk full'):
            write_new(output, b'partial')
        self.assertFalse(output.exists())
        write_new(output, b'retry')
        self.assertEqual(output.read_bytes(), b'retry')

    def test_cli_rejects_images_on_cover_and_body(self):
        # Call the CLI entry point in this process so the network guard applies.
        from contextlib import redirect_stderr
        from io import StringIO
        from src.converter.__main__ import main

        for heading in ('# Cover', '## Body'):
            Path('image.md').write_text(heading + '\n![photo](https://example.invalid/image.png)')
            errors = StringIO()
            with patch.object(sys, 'argv', ['converter', 'image.md']), redirect_stderr(errors):
                with self.assertRaises(SystemExit) as exit_info:
                    main()
            self.assertEqual(exit_info.exception.code, 2)
            self.assertIn('offline CLI', errors.getvalue())
            self.assertFalse(Path('image.pptx').exists())
        self.download.assert_not_called()

    def test_offline_mode_never_fetches_images(self):
        for picture in ('![x](https://example.invalid/photo)', '<img src="https://example.invalid/photo">'):
            converter = MarkdownToPptConverter('## Image\n' + picture, 'test.pptx')
            with self.assertRaisesRegex(ValueError, 'offline CLI'):
                converter.build_presentation(allow_remote_images=False)
        self.download.assert_not_called()


if __name__ == '__main__':
    unittest.main()
