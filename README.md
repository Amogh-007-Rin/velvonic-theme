# Velvonic Theme for Zed

A low-glare dark theme extension for [Zed](https://zed.dev/) combining **Cursor Dark's** neutral charcoal workbench surfaces (`#141414` / `#181818` / `#1f1f1f`) with **Binaryify One Dark Pro's** high-contrast syntax highlighting.

## Variants Included

1. **Velvonic Theme** — Classic One Dark Pro syntax where local variables are coral red (`#e06c75`), faithful to Binaryify's signature palette.
2. **Velvonic Theme (Balanced)** — Identical neutral-charcoal UI with neutral ivory (`#abb2bf`) local variables and coral-red (`#e06c75`) properties, tags, and parameters for lower visual noise in dense TypeScript and Rust codebases.

## Color Palette

### UI & Workbench Surfaces

| Surface / Role | Hex | Usage |
| :--- | :--- | :--- |
| Outer Chrome | `#141414` | Window frame, title bar, status bar, tab bar, panels |
| Primary Editor Canvas | `#181818` | Editor background, active tab, integrated terminal |
| Active Line / Elevated | `#1f1f1f` | Active line highlight, context menus, popups |
| Form Controls | `#242424` | Buttons, inputs, search controls |
| Hairline Borders | `#2b2b2b` | Panel dividers and pane borders |
| Focus Accent | `#4d93f8` / `#61afef` | Focused borders, active text, and icon accents |

### Syntax Highlighting (One Dark Pro)

| Semantic Role | Hex | Contrast vs `#181818` |
| :--- | :--- | :--- |
| Default Text / Punctuation | `#abb2bf` | 8.33:1 |
| Variables, Properties, Tags | `#e06c75` | 5.56:1 |
| Strings & Git Added | `#98c379` | 8.81:1 |
| Types, Enums, Constructors | `#e5c07b` | 10.28:1 |
| Functions & Labels | `#61afef` | 7.51:1 |
| Keywords & Preprocessor | `#c678dd` | 6.03:1 |
| Operators, Regex, Escapes | `#56b6c2` | 7.50:1 |
| Numbers, Booleans, Constants | `#d19a66` | 7.21:1 |
| Comments (Italic) | `#5c6370` | 2.94:1 (intentionally muted) |

## Installation

### From Zed Extensions (Recommended)
1. Open Zed and press `Cmd+Shift+X` (macOS) or `Ctrl+Shift+X` (Linux/Windows) to open **Extensions**.
2. Search for **Velvonic Theme** and click **Install**.
3. Open the Theme Selector (`Cmd+K Cmd+T` / `Ctrl+K Ctrl+T`) and choose **Velvonic Theme** or **Velvonic Theme (Balanced)**.

### As a Local Dev Extension
1. Clone this repository:
   ```bash
   git clone https://github.com/Amogh-007-Rin/velvonic-theme.git
   ```
2. In Zed, open the Command Palette and run `zed: install dev extension`.
3. Select the cloned `velvonic-theme` directory.

### Manual Theme File Copy
Copy `themes/velvonic-theme.json` into your Zed themes directory:
- **macOS / Linux:** `~/.config/zed/themes/velvonic-theme.json`
- **Windows:** `%APPDATA%\Zed\themes\velvonic-theme.json`

## Recommended Zed Settings

For the richest semantic differentiation across TypeScript, Rust, and Python alongside Tree-sitter captures, enable combined semantic tokens in your Zed `settings.json`:

```json
{
  "theme": {
    "mode": "dark",
    "dark": "Velvonic Theme"
  },
  "semantic_tokens": "combined"
}
```

## Validation

Run the included validation script to verify 8-digit RGBA hex formatting, required Tree-sitter syntax keys, terminal ANSI colors, `extension.toml` metadata, and WCAG AA (`>= 4.5:1`) contrast ratios for primary syntax tokens:

```bash
python scripts/validate_theme.py
```

## License

[MIT](LICENSE)
