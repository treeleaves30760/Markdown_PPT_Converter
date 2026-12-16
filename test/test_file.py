"""Check that a presentation using the bundled slide layouts can be reopened."""
from io import BytesIO
import unittest

from pptx import Presentation


class LayoutTests(unittest.TestCase):
    def test_default_layouts(self):
        presentation = Presentation()
        for i in range(10):
            presentation.slides.add_slide(presentation.slide_layouts[i])
        data = BytesIO()
        presentation.save(data)
        data.seek(0)
        self.assertEqual(len(Presentation(data).slides), 10)


if __name__ == '__main__':
    unittest.main()
