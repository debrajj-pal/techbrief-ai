# TechBrief AI — UI/UX Design System (`skills.md`)

## 1. Visual Aesthetic (Chronicle-Style Dark Slate)
- **Canvas:** Radial dark-slate gradient (`#171f33` → `#0d1321` → `#0a0f1c`) with high-contrast slate text (`#e2e8f0`, `#f8fafc`).
- **Cards (`mc-card`):** Elevated translucent slate (`rgba(20, 27, 45, 0.85)`), `14px` border radius, subtle `1px solid rgba(148, 163, 184, 0.14)` border, soft drop shadow.
- **Accents:** Indigo gradient (`#6366f1` → `#4f46e5`) for primary buttons and brand icon; Sky blue (`#60a5fa`) and Amber (`#fbbf24`) for stat highlights; Emerald (`#10b981`) for `Verified` badges and Amber (`#f59e0b`) for `Partial` badges.

## 2. Layout Architecture (2-Column Command Center)
- **Header & Launch Bar:** Brand identity + `New Mission` button on top; inline topic input, mode selector, and `Run Mission` CTA below.
- **Left Panel (1.15fr):**
  - `Mission Progress` card with progress bar, Avg Quality, Sources count, and monospace Mission ID.
  - `Live Activity` feed with live status dot and timestamped steps (isolated per mission).
  - `Mission History` card segregated into `Today` and `Earlier` groups with mode tags and active-mission indicator.
- **Right Panel (2.35fr):**
  - `Research Findings` card with Executive Summary and structured findings.
  - `Exports` bar with 1-click `PDF`, `DOCX`, `JSON`, `CSV`, and `Markdown` downloads.
  - Collapsible `Follow-up Q&A` expander scoped to the active brief.

## 3. Mobile Responsiveness Rules (`< 768px`)
- Wrap desktop findings table in an `overflow-x: auto` container.
- Below `768px`, hide `<thead>` and convert each `<tr>` into a stacked dark card (`rgba(15, 23, 42, 0.65)`) with `white-space: normal` on titles so zero text clips horizontally.

## 4. Technical & Export Standards
- Escape all dynamic HTML strings with `html.escape()` to prevent broken markup.
- Use `fpdf2` with `pdf.epw` and `new_x="LMARGIN", new_y="NEXT"` for reliable multi-page PDF generation, and `python-docx` for `.docx` reports.