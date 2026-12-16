"""Drive the installed desktop callbacks with fake dialogs; no display needed."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from src.gui import pyqt_gui, tk_gui


class DesktopTests(unittest.TestCase):
    @patch.object(tk_gui, 'messagebox')
    @patch.object(tk_gui.simpledialog, 'askstring')
    @patch.object(tk_gui.converter, 'MarkdownToPptConverter')
    def test_tk_cancel_success_and_failure(self, converter, dialog, messages):
        window = SimpleNamespace(textarea=Mock(), progress={})
        window.textarea.get.return_value = '# Deck'
        dialog.return_value = None
        tk_gui.Application.convert(window)
        converter.assert_not_called()
        dialog.return_value = 'output'
        tk_gui.Application.convert(window)
        converter.assert_called_once_with('# Deck', 'output.pptx')
        self.assertEqual(window.progress['value'], 100)
        converter.return_value.convert.side_effect = OSError('disk full')
        tk_gui.Application.convert(window)
        messages.showerror.assert_called_once()
        messages.showinfo.assert_called_once()
        self.assertEqual(window.progress['value'], 0)

    @patch.object(pyqt_gui, 'QMessageBox')
    @patch.object(pyqt_gui, 'QFileDialog')
    @patch.object(pyqt_gui.converter, 'MarkdownToPptConverter')
    def test_qt_uses_filename_not_selected_filter(self, converter, dialog, messages):
        window = SimpleNamespace(textarea=Mock(), progress=Mock())
        window.textarea.toPlainText.return_value = '# Deck'
        dialog.getSaveFileName.return_value = ('', 'PowerPoint files')
        pyqt_gui.Application.convert(window)
        converter.assert_not_called()
        dialog.getSaveFileName.return_value = ('demo.pptx', '')
        pyqt_gui.Application.convert(window)
        converter.assert_called_once_with('# Deck', 'demo.pptx')
        converter.return_value.convert.side_effect = ValueError('no slides')
        pyqt_gui.Application.convert(window)
        messages.critical.assert_called_once()
        messages.information.assert_called_once()
        window.progress.setValue.assert_called_with(0)
