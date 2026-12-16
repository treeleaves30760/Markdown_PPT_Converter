# Markdown to PowerPoint — browser app

[Try the app](https://markdown-ppt-converter.vercel.app/) · [Local Python CLI and desktop apps](../README.md)

From `frontend/`, with Node.js 24 and npm:

```sh
npm ci
npm run dev
```

Visit <http://localhost:3000>. Select **Quick Example → Use This Example → Convert to PowerPoint**. The example should download one editable, eight-slide `.pptx`. You can also paste the [Traditional Chinese example](../example/example-zh.md) for a seven-slide deck. Empty input or separators alone should show an error without a download.

The editor in `src/app/page.tsx` passes text to `src/lib/converter.tsx`. PptxGenJS creates the file in the browser; `writeFile()` starts the download. A Python service is not required. The web converter handles text slides, not remote image downloads.

## Before submitting a change

```sh
npm run lint
npm audit --omit=dev
npm run build
npm start
```

Repeat the two example conversions on the production build and open the decks to check titles and list items. Keep the lockfile in sync. The `image-size` override is scoped to PptxGenJS, which excludes that Node-only dependency from its browser entry. Revisit the override before using PptxGenJS on a server.
