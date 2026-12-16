# Markdown to PowerPoint Converter

Turn a Markdown outline into an editable `.pptx` presentation. Start with a `#` cover, put `---` between slides, and use `##` headings and `-` bullets for the content.

**[Try it in your browser](https://markdown-ppt-converter.vercel.app/) · [English example](example/example.md) · [繁體中文範例](example/example-zh.md)**

In the browser, open **Quick Example**, paste the outline into the editor and choose **Convert to PowerPoint**. You can also write your own outline or draft one with the optional [Markdown Presentation Creator](https://chat.openai.com/g/g-YiXZ7cBcg-markdown-presentation-creator). No AI account is needed to convert a file.

## Quick start

For local conversion, use a fresh Python 3.11+ environment. From a terminal:

```sh
git clone https://github.com/treeleaves30760/Markdown_PPT_Converter.git
cd Markdown_PPT_Converter
python -m pip install -r requirements-core.txt
python -m src.converter example/example.md -o demo.pptx
```

Open `demo.pptx`: it should contain eight slides, from **Artificial Intelligence: An Overview** to **Future Directions**. No GUI, Office installation or network connection is needed to run this command after installing dependencies.

```sh
python -m src.converter example/example-zh.md -o slides/intro.pptx
python -m src.converter --help
```

The second example creates seven slides. The CLI reads UTF-8, creates missing output directories, and refuses to overwrite an existing file. Omit `-o` to create a `.pptx` next to the input. The offline CLI rejects image links rather than fetching them.

## Desktop apps

After installing the core dependencies, choose **one** interface:

| Interface | Install | Run |
|---|---|---|
| PyQt | `python -m pip install PyQt6` | `python main.py` |
| Tk | `python -m pip install ttkbootstrap` (requires Tk for your Python) | `python main.py --tk` |

Import a file or paste Markdown, then choose **Convert**. The older `Start_GUI.bat` and `Start_GUI.sh` launchers install the full `requirements.txt` environment instead.

## Python API

```python
from src.converter.converter import MarkdownToPptConverter

converter = MarkdownToPptConverter('example/example.md', 'example.pptx', mode=1)
converter.convert()
```

Pass the source path to the constructor, not to `convert()`. For a string, omit `mode=1`: `MarkdownToPptConverter('# Title', 'title.pptx').convert()`. Unlike the CLI, `convert()` can replace an existing output file. The desktop and Python interfaces can download embedded images; only use trusted input with them.

## Tests

```sh
python -m unittest discover -s test -p test_converter.py
```

To run the full suite including the two Flask entry points and desktop callbacks, install Flask, PyQt6 and ttkbootstrap, then run `python -m unittest discover -s test`. The tests use local examples and temporary output files.

## Build Instructions

To create standalone executables for Windows and macOS, follow these steps:

### Prerequisites

1. Ensure you have PyInstaller installed:

   ```bash
   pip install pyinstaller
   ```

2. Make sure your project structure is correctly set up.

### Building the Application

1. Create icon files for your application:
   - For Windows: Create a .ico file
   - For macOS: Create a .icns file

2. Update the icon paths in `build/build_release.py`. Run the following commands from the repository root.

3. To build the application:

   - On Windows:

     ```bash
     python build/build_release.py
     ```

   - On macOS:

     ```bash
     python build/build_release.py
     ```

4. The executable will be created in the `dist` folder.

### Distribution

- For Windows: Distribute the .exe file from the `dist` folder.
- For macOS: Distribute the .app file from the `dist` folder.

### Notes

- Test the executables thoroughly on fresh systems to ensure all dependencies are correctly bundled.
- You may need to adjust the PyInstaller arguments in `build_release.py` based on your specific project structure and requirements.
- Consider using tools like Inno Setup (Windows) or Disk Utility (macOS) to create installers or DMG files for easier distribution.

## Format

Below is an example of a markdown file:

```markdown
# Introduction to Stable Diffusion

---

## Table of Contents

1. What is Stable Diffusion?
2. Core Features
3. Use Cases
4. Advantages
5. Limitations

---

## What is Stable Diffusion?

Stable Diffusion is a deep learning model used for generating high-quality images. It can create images based on textual descriptions or edit and enhance existing images.

---

## Core Features

- **Text-to-Image Conversion**: Ability to generate images based on natural language descriptions.
- **Image-to-Image Transformation**: Can transform input images into images of a different style.
- **High-Resolution Support**: Capable of generating high-quality, high-resolution images.
- **Wide Range of Applications**: Suitable for various fields such as art creation, game development, entertainment industry, etc.

---

## Use Cases

- **Art Creation**: Artists and designers use Stable Diffusion to create new artworks.
- **Content Generation**: Automatically generate visual content for social media, advertising, and other domains.
- **Game Development**: Generate game scenes, characters, or textures.

---

## Advantages

- **Fast and Efficient**: Stable Diffusion can generate high-quality images faster compared to traditional image generation techniques.
- **Flexibility**: Users can control the style and details of the generated images by adjusting parameters.

---

## Limitations

- **Creative Constraints**: Generated images may be limited by the training data and may not always fully meet the user's creative requirements.
- **Quality Fluctuations**: While it can produce high-quality images most of the time, there may be instances of unstable image quality.
```

| Usage         | Sign  | Example                         |
|---------------|-------|----------------------------------|
| Page break    | `---` | `---`                            |
| Title         | `#`   | `# PPT to AI`                    |
| Page Title    | `##`  | `## What is AI`                  |
| List Number   | `1.`  | `1. **The usage of AI**`         |
| List Points   | `-`   | `- **AI Development**`           |
