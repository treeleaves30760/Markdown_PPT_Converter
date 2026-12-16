"""Shared response handling for the two Flask entry points."""
from io import BytesIO

from flask import current_app, jsonify, request, send_file

from .converter import MarkdownToPptConverter


def convert_request():
    data = request.get_json(silent=True)
    content = data.get('markdown') if isinstance(data, dict) else None
    if not isinstance(content, str) or not content.strip():
        return jsonify({'error': 'No markdown content provided'}), 400

    try:
        filename = 'presentation.pptx'
        deck = MarkdownToPptConverter(content, filename).build_presentation()
        # The WSGI response owns the buffer. No open file to unlink on Windows.
        output = BytesIO()
        deck.save(output)
        output.seek(0)
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation',
            as_attachment=True,
            download_name=filename,
        )
    except ValueError:
        return jsonify({'error': 'Could not convert the Markdown input'}), 400
    except Exception:
        current_app.logger.exception('PowerPoint conversion failed')
        return jsonify({'error': 'Could not create the presentation'}), 500
