# Specification: Modern UI/UX Redesign

**Status**: In Progress  
**Priority**: High  
**Created**: 2026-11-30  
**Owner**: Design & Frontend Team

## Overview

Redesign the Frankenstein-Lingua user interface to move from Streamlit's default "academic/arcaic" aesthetic to a modern, production-ready, consumer-grade experience that rivals applications like Vercel, Linear, and Raycast.

## Goals

1. **Modern Visual Design**: Implement a cohesive design system with glassmorphism, smooth animations, and professional aesthetics
2. **Enhanced Interactivity**: Add drag-drop uploads, real-time previews, and fluid micro-interactions
3. **Professional Layout**: Create dashboard-style layouts with proper information hierarchy
4. **Responsive Design**: Ensure mobile-first responsive design
5. **Performance**: Optimize load times and animations for smooth 60fps experience

## Requirements

### Functional Requirements

#### FR-1: Audio Upload Interface
- **Description**: Modernize the audio file upload experience
- **Details**:
  - Large drag-and-drop zone with visual feedback
  - Support for WAV, MP3, FLAC formats (max 50MB)
  - Instant audio waveform preview after upload
  - Progress indicator during processing
  - Validation with helpful error messages

#### FR-2: Species Selection Interface
- **Description**: Create an engaging species selector
- **Details**:
  - Grid layout with visual cards for each species
  - Species icons/illustrations
  - Hover states reveal additional information
  - Filter by family (Cetaceans, Primates, Corvids, Elephants)
  - Selected state with cyan glow effect

#### FR-3: Results Dashboard
- **Description**: Display analysis results in a professional dashboard
- **Details**:
  - Hero metric card showing confidence score
  - Interactive spectrogram with zoom/pan capabilities
  - Expandable sections for detailed analysis
  - Scientific references in collapsible cards
  - Export/share functionality

#### FR-4: Real-time Audio Player
- **Description**: Custom audio player with visualization
- **Details**:
  - Waveform display with progress indicator
  - Play/pause controls with keyboard shortcuts (spacebar)
  - Volume control
  - Scrubbing/seeking functionality
  - Time display (current/total)

#### FR-5: Comparison View
- **Description**: Side-by-side comparison of species translations
- **Details**:
  - Split-screen layout
  - Synchronized playback option
  - Visual diff of spectrograms
  - Similarity score visualization
  - Semantic mapping diagram

### Non-Functional Requirements

#### NFR-1: Performance
- Initial page load < 2 seconds
- Audio processing feedback within 500ms
- Smooth 60fps animations
- Lazy loading for heavy components

#### NFR-2: Accessibility
- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatible
- Minimum 4.5:1 contrast ratio
- Focus indicators on all interactive elements

#### NFR-3: Browser Compatibility
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

#### NFR-4: Responsive Design
- Mobile: 320px - 767px
- Tablet: 768px - 1023px
- Desktop: 1024px+

## Design System

### Color Palette
See `.kiro/steering/ui-design-system.md` for complete palette.

**Primary Colors**:
- Cyan: `#00f2fe`
- Blue: `#4facfe`
- Emerald: `#10b981`

**Backgrounds**:
- Base: `#0a0e1a`
- Card: `rgba(20, 25, 36, 0.8)`

### Typography
- Display: Space Grotesk
- Body: Inter
- Code: JetBrains Mono

### Spacing
8px grid system: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128

## Technical Implementation

### Component Architecture

```
src/ui/
├── components/
│   ├── AudioUploader.py          # Drag-drop upload with preview
│   ├── SpeciesSelector.py        # Grid-based species picker
│   ├── AudioPlayer.py            # Custom player with waveform
│   ├── SpectrogramViewer.py      # Interactive spectrogram
│   ├── MetricCard.py             # Animated metric display
│   ├── ComparisonView.py         # Side-by-side comparison
│   └── ResultsDashboard.py       # Main results layout
├── layouts/
│   ├── MainLayout.py             # Base layout with sidebar
│   ├── DashboardLayout.py        # Grid-based dashboard
│   └── CompareLayout.py          # Two-column layout
├── styles/
│   ├── global.css                # Global styles and variables
│   ├── animations.css            # Reusable animations
│   └── components.css            # Component-specific styles
└── utils/
    ├── theme.py                  # Theme configuration
    └── animations.py             # Animation helpers
```

### Custom Components

For advanced interactivity beyond Streamlit's capabilities:

1. **React Audio Player** (streamlit-component)
   - Built with React + Web Audio API
   - Real-time waveform visualization
   - Smooth playback controls

2. **Interactive Spectrogram** (streamlit-component)
   - Built with React + D3.js
   - Zoom, pan, selection capabilities
   - Annotation support

3. **Comparison Widget** (streamlit-component)
   - Built with React
   - Synchronized multi-track playback
   - Visual diff highlighting

## User Flows

### Flow 1: Upload and Decode Audio
1. User lands on home page
2. Sees prominent upload zone
3. Drags audio file or clicks to browse
4. Instant preview of waveform appears
5. User selects target species (optional)
6. Clicks "Decode" button
7. Loading state with skeleton screen
8. Results dashboard appears with animations
9. User explores interactive spectrogram
10. User downloads report or shares link

### Flow 2: Inter-Species Translation
1. User navigates to "Router" tab
2. Selects source species from grid
3. Uploads or selects existing audio
4. Selects target species
5. Clicks "Translate" button
6. Side-by-side comparison view loads
7. User plays both audio versions
8. Views semantic mapping visualization
9. Exports translation report

## Testing Strategy

### Visual Regression Testing
- Capture screenshots of key components
- Compare against baseline images
- Automated via Percy or Chromatic

### Interaction Testing
- Test drag-drop functionality
- Verify audio playback controls
- Test responsive breakpoints
- Validate keyboard navigation

### Performance Testing
- Lighthouse CI scores: 90+ on all metrics
- Animation frame rate monitoring
- Load time under various network conditions

## Success Metrics

- **User Engagement**: Time on page increased by 40%
- **Task Completion**: Upload-to-results flow completion rate > 85%
- **Performance**: Lighthouse score > 90
- **Accessibility**: WCAG 2.1 AA compliance 100%
- **User Feedback**: Net Promoter Score > 8/10

## Milestones

- [x] ~~Design system documentation~~
- [ ] Component library implementation
- [ ] Audio upload interface
- [ ] Species selector interface
- [ ] Results dashboard
- [ ] Custom audio player
- [ ] Comparison view
- [ ] Integration testing
- [ ] Performance optimization
- [ ] Accessibility audit
- [ ] User acceptance testing

## Dependencies

- Streamlit 1.49+
- streamlit-components-template
- React 18+
- D3.js for visualizations
- Web Audio API
- CSS3 for animations

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Streamlit limitations for custom UI | High | Medium | Build custom React components via streamlit-components |
| Performance issues with animations | Medium | Low | Use CSS transforms (GPU-accelerated), lazy loading |
| Browser compatibility issues | Medium | Medium | Polyfills, progressive enhancement |
| Accessibility violations | High | Low | Regular audits with axe-core, manual testing |

## References

- [Streamlit Components Documentation](https://docs.streamlit.io/library/components)
- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- Design inspiration: Vercel, Linear, Raycast, Arc Browser
