# Feature: CSS-driven user interface (proposal)

Status: proposal. Branch `AINO-render-init`. Decided by the user: the interface is styled from CSS, uses litehtml, and replaces MyGUI for all windows. Nothing is implemented.

## 1. Goal

Every window is an HTML document with a CSS file. A theme is a CSS file. The user can change the look without recompiling. The UI is drawn by our renderer (RHI, milestone M5), not by MyGUI.

## 2. Engine: litehtml (checked on the project page)

- BSD-3 license. C++17. No drawing library and no font library are required: litehtml parses HTML and CSS and computes layout. We implement the `document_container` callback interface to draw text, images, borders and backgrounds (source: https://github.com/litehtml/litehtml, README).
- Supported: CSS2 and most of CSS3, `calc()`, `min()`, `max()`, `clamp()`, partial CSS Grid, flexbox, focus and keyboard navigation, `<details>`, inline SVG (through the Cairo container only). Not supported in full: CSS Grid (partial), and the page says it is "not yet fully compatible" with browsers.
- No JavaScript. All behaviour is C++. Window logic, data and events stay in code. HTML and CSS only describe structure and look.

Consequences:
- Text, images and clipping go through our renderer. A font rasterizer is needed (see section 4).
- Form controls are limited. Text input needs our own widget, as the Lua UI already does (`components/lua_ui/textedit.cpp`).

## 3. What exists today (code facts)

| Item | Count or fact |
|---|---|
| Window layouts | 61 XML layouts in `files/data/mygui/` (88 files in that directory, including skins). |
| Source files including MyGUI headers | 166. |
| Widgets | `components/widgets` (17 files use MyGUI). |
| Fonts | `components/fontloader` uses `MyGUI::ResourceTrueTypeFont` and `MyGUI::ResourceManualFont`. Text rasterizing depends on MyGUI. |
| Lua UI API for mods | `components/lua_ui` (`element`, `container`, `flex`, `image`, `input`, `text`, `textedit`, `layers`, `content.lua`). Built on MyGUI widgets. |
| Platform | `components/myguiplatform` (MyGUI render platform on OSG and GL). |

So replacing MyGUI touches the windows, the fonts, the widgets, the Lua UI API and the render platform.

## 4. Architecture

```
Window definition: files/ui/<window>.html + files/ui/theme.css
        |
UI document (litehtml): parse, style, layout                    [litehtml]
        |
Draw adapter (document_container): boxes, borders, text, images  [components/uirender]
        |
Text: font atlas from FreeType (no MyGUI)                        [components/textrender]
        |
Renderer: UI pass in the frame graph (M5)                        [components/rhi, framegraph]

Window logic (C++): one controller per window, binds data and handles events.
No script in the HTML.
```

Module rules (from `render-architecture.md`, section 0):
- `uirender` draws what litehtml describes. It does not know what a window is.
- Each window is a controller plus one HTML file. The controller holds state; the HTML only describes it.
- The CSS theme is one file, read at start-up and on request. Changing it does not change code.
- Layouts are text files. They can be diffed and checked by a tool (`uicheck`, later): missing ids, unknown classes, invalid CSS.

## 5. Migration

1. **Pilot: the settings window.** It is large and self-contained. It exercises forms, sliders, check boxes, tabs and scrolling. It shows whether litehtml plus our draw adapter is good enough.
2. **Shared pieces**: text rendering, the draw adapter, input routing and focus.
3. **Window by window**, in order of use: HUD, dialogue, inventory, magic, map, journal, then the rest. 61 layouts in total.
4. **Remove MyGUI** only when every window and the Lua UI API have moved.

Principle 10 applies: while a window is not moved, the MyGUI version stays.

## 6. Risks

- litehtml is "not yet fully compatible" with browsers. Some layouts may need workarounds, and the gaps must be recorded.
- Text input, focus rings and drag operations are not part of litehtml's core. They must be written in C++.
- Lua UI compatibility (Q28). Mods that use `openmw.ui` depend on the MyGUI-based implementation.
- Performance. litehtml re-layouts on change. Windows that change every frame (HUD) need care: update only the changed boxes.
- Font metrics. Text width must match between the layout engine and the rasterizer, or lines will break in the wrong place.

## 7. Open questions

- **Q28.** Lua UI (`openmw.ui`): keep the API for mods, or let it break in this version?
- **Q29.** Font stack: FreeType directly with our own atlas (recommended), or a text-shaping library as well (HarfBuzz) for complex scripts?
- **Q30.** Is the settings window the pilot (recommended)?

See `docs/agents/OPEN_QUESTIONS.md`.
