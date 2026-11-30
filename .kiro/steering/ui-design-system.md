---
name: "UI Design System"
description: "Modern UI/UX guidelines and component library for Frankenstein-Lingua"
inclusion: auto
---

# Frankenstein-Lingua UI Design System

## Design Philosophy

**Goal**: Create a modern, fluid, and intuitive interface that makes complex bioacoustic analysis feel accessible and engaging. Move away from Streamlit's default "academic/arcaic" aesthetic to a production-ready, consumer-grade experience.

## Visual Identity

### Color Palette

```css
/* Primary Colors */
--cyan-primary: #00f2fe;
--blue-secondary: #4facfe;
--emerald-accent: #10b981;
--violet-accent: #8b5cf6;

/* Background Layers */
--bg-base: #0a0e1a;
--bg-elevated: #131720;
--bg-card: rgba(20, 25, 36, 0.8);

/* Text Colors */
--text-primary: #e2e8f0;
--text-secondary: #94a3b8;
--text-tertiary: #64748b;

/* Semantic Colors */
--success: #10b981;
--warning: #f59e0b;
--error: #ef4444;
--info: #3b82f6;

/* Borders & Dividers */
--border-subtle: rgba(0, 242, 254, 0.12);
--border-medium: rgba(0, 242, 254, 0.25);
--border-strong: rgba(0, 242, 254, 0.5);
```

### Typography Scale

```css
/* Font Families */
--font-display: 'Space Grotesk', sans-serif;
--font-body: 'Inter', -apple-system, sans-serif;
--font-mono: 'JetBrains Mono', monospace;

/* Font Sizes */
--text-xs: 0.75rem;    /* 12px */
--text-sm: 0.875rem;   /* 14px */
--text-base: 1rem;     /* 16px */
--text-lg: 1.125rem;   /* 18px */
--text-xl: 1.25rem;    /* 20px */
--text-2xl: 1.5rem;    /* 24px */
--text-3xl: 1.875rem;  /* 30px */
--text-4xl: 2.25rem;   /* 36px */

/* Font Weights */
--weight-normal: 400;
--weight-medium: 500;
--weight-semibold: 600;
--weight-bold: 700;
```

### Spacing System

Based on 8px grid:
```
4px, 8px, 12px, 16px, 24px, 32px, 48px, 64px, 96px, 128px
```

### Border Radius

```css
--radius-sm: 6px;
--radius-md: 10px;
--radius-lg: 14px;
--radius-xl: 20px;
--radius-2xl: 28px;
--radius-full: 9999px;
```

### Shadows

```css
--shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.12);
--shadow-md: 0 4px 16px rgba(0, 0, 0, 0.16);
--shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.24);
--shadow-xl: 0 12px 48px rgba(0, 0, 0, 0.32);
--shadow-glow: 0 0 24px rgba(0, 242, 254, 0.3);
```

## Component Library

### Buttons

#### Primary Button
```css
background: linear-gradient(135deg, #00f2fe, #4facfe);
color: #0a0e1a;
font-weight: 700;
border-radius: var(--radius-full);
padding: 12px 24px;
box-shadow: 0 4px 18px rgba(0, 242, 254, 0.35);
transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);

/* Hover */
transform: translateY(-2px);
box-shadow: 0 6px 28px rgba(0, 242, 254, 0.5);
```

#### Secondary Button
```css
background: rgba(79, 172, 254, 0.1);
color: #4facfe;
border: 1px solid rgba(79, 172, 254, 0.3);
border-radius: var(--radius-full);
padding: 12px 24px;
backdrop-filter: blur(10px);

/* Hover */
background: rgba(79, 172, 254, 0.2);
border-color: rgba(79, 172, 254, 0.5);
```

#### Icon Button
```css
width: 40px;
height: 40px;
border-radius: var(--radius-md);
background: rgba(255, 255, 255, 0.05);
display: flex;
align-items: center;
justify-content: center;

/* Hover */
background: rgba(255, 255, 255, 0.1);
```

### Cards

#### Glass Card
```css
background: rgba(20, 25, 36, 0.65);
border: 1px solid rgba(0, 242, 254, 0.18);
border-radius: var(--radius-lg);
backdrop-filter: blur(14px);
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
padding: 24px;

/* Hover */
border-color: rgba(0, 242, 254, 0.35);
box-shadow: 0 10px 40px rgba(0, 242, 254, 0.15);
```

#### Metric Card
```css
background: linear-gradient(135deg, rgba(0, 242, 254, 0.08), rgba(79, 172, 254, 0.08));
border: 1px solid rgba(0, 242, 254, 0.2);
border-radius: var(--radius-xl);
padding: 20px;

/* Value Display */
font-family: var(--font-mono);
font-size: var(--text-3xl);
font-weight: var(--weight-bold);
color: var(--cyan-primary);
```

### Inputs

#### Text Input
```css
background: rgba(255, 255, 255, 0.03);
border: 1px solid rgba(255, 255, 255, 0.1);
border-radius: var(--radius-md);
color: var(--text-primary);
padding: 12px 16px;
font-size: var(--text-base);

/* Focus */
border-color: var(--cyan-primary);
box-shadow: 0 0 0 3px rgba(0, 242, 254, 0.1);
outline: none;
```

#### File Upload Zone
```css
background: rgba(0, 242, 254, 0.03);
border: 2px dashed rgba(0, 242, 254, 0.3);
border-radius: var(--radius-xl);
padding: 48px;
text-align: center;
cursor: pointer;
transition: all 0.3s ease;

/* Hover / Drag Active */
background: rgba(0, 242, 254, 0.08);
border-color: var(--cyan-primary);
border-style: solid;
```

### Audio Player

#### Waveform Display
```css
background: rgba(0, 0, 0, 0.3);
border-radius: var(--radius-lg);
padding: 16px;
height: 120px;

/* Waveform bars */
fill: url(#gradient); /* cyan to blue gradient */
opacity: 0.8;

/* Progress indicator */
stroke: var(--cyan-primary);
stroke-width: 2px;
```

#### Spectrogram Viewer
```css
background: rgba(0, 0, 0, 0.5);
border-radius: var(--radius-lg);
overflow: hidden;

/* Color scale: dark blue → cyan → yellow → red */
/* Use viridis or plasma colormap */
```

### Navigation

#### Tab Bar
```css
background: rgba(10, 18, 34, 0.75);
border-radius: var(--radius-lg);
padding: 6px;
display: flex;
gap: 4px;

/* Tab Item */
padding: 10px 20px;
border-radius: var(--radius-md);
color: var(--text-secondary);
transition: all 0.2s ease;

/* Active Tab */
background: linear-gradient(135deg, #00f2fe, #4facfe);
color: #0a0e1a;
font-weight: 600;
```

#### Sidebar
```css
width: 280px;
background: rgba(13, 17, 28, 0.9);
border-right: 1px solid rgba(0, 242, 254, 0.12);
backdrop-filter: blur(20px);
padding: 24px;

/* Section Header */
font-size: var(--text-xs);
font-weight: var(--weight-semibold);
color: var(--text-tertiary);
text-transform: uppercase;
letter-spacing: 0.05em;
margin-bottom: 12px;
```

## Animation Patterns

### Transitions
```css
/* Standard */
transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);

/* Smooth (hover) */
transition: all 0.3s cubic-bezier(0.4, 0, 0.6, 1);

/* Bouncy (interactive) */
transition: all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
```

### Loading States

#### Skeleton Screen
```css
background: linear-gradient(
  90deg,
  rgba(255, 255, 255, 0.03) 0%,
  rgba(255, 255, 255, 0.08) 50%,
  rgba(255, 255, 255, 0.03) 100%
);
background-size: 200% 100%;
animation: shimmer 1.5s infinite;

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}
```

#### Pulse Effect
```css
animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

### Micro-interactions

#### Button Press
```css
/* Active State */
transform: scale(0.98);
box-shadow: 0 2px 8px rgba(0, 242, 254, 0.2);
```

#### Card Hover
```css
transform: translateY(-4px);
box-shadow: 0 12px 40px rgba(0, 242, 254, 0.2);
```

#### Icon Spin (processing)
```css
animation: spin 1s linear infinite;

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
```

## Layout Patterns

### Dashboard Grid
```css
display: grid;
grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
gap: 24px;
```

### Two-Column Compare
```css
display: grid;
grid-template-columns: 1fr 1fr;
gap: 32px;

@media (max-width: 768px) {
  grid-template-columns: 1fr;
}
```

### Hero Section
```css
padding: 96px 0 64px;
text-align: center;
background: radial-gradient(
  circle at 50% 20%,
  rgba(0, 242, 254, 0.15) 0%,
  transparent 50%
);
```

## Component Usage Guidelines

### Audio Upload Interface
1. Large drag-drop zone with icon
2. Supported formats badge (WAV, MP3, FLAC)
3. File size limit display (max 50MB)
4. Instant preview after upload
5. Processing progress bar

### Species Selector
1. Grid of cards with species icons
2. Hover reveals full name and category
3. Selected state with cyan border glow
4. Quick filter by family (Cetaceans, Primates, etc.)

### Results Display
1. Hero metric at top (confidence score)
2. Expandable sections for details
3. Visual spectrogram with annotations
4. Scientific references in collapsible card
5. Download/share buttons

### Comparison View
1. Split-screen layout
2. Synchronized audio playback
3. Overlay spectrograms option
4. Similarity score prominent
5. Semantic mapping visualization

## Accessibility

- Minimum contrast ratio: 4.5:1 for text
- Focus indicators visible on all interactive elements
- ARIA labels on custom components
- Keyboard navigation support
- Screen reader friendly descriptions

## Performance Guidelines

- Lazy load heavy components
- Virtualize long lists
- Optimize images and assets
- Use CSS transforms for animations (GPU accelerated)
- Debounce search inputs (300ms)
- Cache audio processing results

## Implementation Notes

For Streamlit customization:
1. Use `st.markdown()` with unsafe HTML for complex layouts
2. Create custom components with `streamlit.components.v1`
3. Use `st.session_state` for smooth interactions
4. Inject CSS via `<style>` tags
5. Consider React components for advanced interactivity
