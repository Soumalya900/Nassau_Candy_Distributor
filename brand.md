# Nassau Candy: Brand & Visual System

> **Note:** Automated extraction from `https://www.nassaucandy.com/` could not connect to local Chrome (`DevToolsActivePort` unavailable). Per user direction (*"ok leav it use brown and white color"*), this system defines a disciplined **brown-and-white** confectionery palette anchored in high-contrast cocoa ink on crisp white paper, with all tokens centralized in `utils/theme.py` and `.streamlit/config.toml` so any colour can be swapped in one place.

## Colour Tokens

| Role | Hex | Where Applied |
| :--- | :--- | :--- |
| **Primary** (`primary`) | `#4A2C1D` | Typographic wordmark, active tab underline, primary chart bars, factory markers |
| **Accent / Highlight** (`accent`) | `#9A4D1E` | Bottleneck emphasis, delay threshold reference line, Expedited/highlight comparison series |
| **Ink** (`ink`) | `#231712` | Page title, section headings, KPI values, body copy (17.5:1 contrast on `#FFFFFF`) |
| **Muted Ink** (`muted_ink`) | `#63534B` | KPI labels, captions, axis ticks, table metadata (7.3:1 contrast on `#FFFFFF`) |
| **Paper** (`paper`) | `#FFFFFF` | Main page canvas, KPI card surfaces, chart backgrounds |
| **Paper Alt** (`paper_alt`) | `#FAF7F4` | Sidebar background, table headers, subtle method callouts |
| **Hairline** (`hairline`) | `#E5DCD5` | 1px card borders, section dividers, sidebar rules, horizontal chart gridlines |

## Sequential Ramp (5 Tints of Primary `#4A2C1D`)

Used for choropleth scales, heatmaps, and multi-step magnitude encodings:

| Step | Hex | Usage |
| :--- | :--- | :--- |
| 1 (Lightest) | `#F4ECE6` | Lowest magnitude / baseline tint |
| 2 | `#DFC7B8` | Low-moderate magnitude |
| 3 | `#B98B6F` | Midpoint magnitude |
| 4 | `#825137` | High magnitude |
| 5 (Darkest / Primary) | `#4A2C1D` | Peak magnitude / slowest / highest volume |

## Typography

| Role | Font Family | Fallback Stack | Notes |
| :--- | :--- | :--- | :--- |
| **Page Title, Wordmark & Section Headings** | `Source Serif 4` | `Georgia, 'Times New Roman', serif` | Used strictly for the header wordmark and section titles |
| **Body, UI Controls, Tables & Charts** | `Source Sans 3` | `'Segoe UI', system-ui, sans-serif` | Paired with `font-variant-numeric: tabular-nums` on all numeric KPIs and tables |
