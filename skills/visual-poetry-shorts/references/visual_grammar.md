# Visual Grammar & Publishing Playbook

## 1. Signature Backdrop Palettes

| Mood | Top Hex | Bottom Hex | Text Color | Shadow Facet Tint |
| :--- | :--- | :--- | :--- | :--- |
| **Klein Blue Sky** | `#0F2FD1` | `#2B5BF5` | `#FFFFFF` (78% alpha) | `#94B8FA` `(0.58, 0.72, 0.98)` |
| **Pure White Studio** | `#FFFFFF` | `#F4F7FB` | `#2A3B52` (72% alpha) | `#C8D8EC` `(0.78, 0.85, 0.93)` |
| **Twilight Lavender** | `#2B235A` | `#5C4C9A` | `#F8F4FF` (80% alpha) | `#A599D6` `(0.65, 0.60, 0.84)` |
| **Mist Celadon** | `#D8E6E2` | `#EEF4F2` | `#2E433E` (75% alpha) | `#9EBAB2` `(0.62, 0.73, 0.70)` |

## 2. Spatial Text Physical Interaction Modes

Keep typography delicate and restrained (monospace typewriter or refined serif, small scale ~18-24px at 1080px width, centered horizontally with wide breathing room):

- **Mode A - 3D Depth Occlusion**: Place the text plane at mid-depth (`Y = 11.5` in Blender). Foreground motifs (`Y < 11.5`) pass physically in front of the text and briefly occlude words; distant motifs (`Y > 11.5`) glide behind it with atmospheric Mist fade.
- **Mode B - Floor Coverage**: Lay the text flat on an infinite studio floor plane so wind-driven petals, leaves, or snow physically sweep across and partially bury the letters before settling.
- **Mode C - Optical Water-Ripple Refraction**: Render the text onto an invisible water surface plane. When hero droplets or petals land, compute radial displacement waves (`dx, dy`) that bend and shimmer the underlying glyphs along 1px gapped concentric rings.

## 3. Standard 11-Second Three-Act Pacing (660 Frames @ 60fps)

| Act | Time Window | Frames (60fps) | Visual Beat | Audio Beat |
| :--- | :--- | :--- | :--- | :--- |
| **Act 1: Stillness & Spark** | `0.00s - 1.55s` | `0 - 93` | Pure backdrop + text; single seed action (paper folds, door cracks open, branch sways) | Tactile Foley (crisp fold, hinge creak, first drop) |
| **Act 2: Wind/Wave Bloom** | `1.55s - 8.20s` | `93 - 492` | Primary gust launches hero motif across text; multi-depth flock or particle wave peaks at `4.5s - 6.0s` | Filtered pink-noise wind swell + Dmaj9 felt-piano arpeggio |
| **Act 3: Quiet Finale** | `8.20s - 11.00s` | `492 - 660` | Swarm exits cleanly; 1 solo hero motif hovers or rests near the centered text | Sustained warm piano chord decaying smoothly to silence |

## 4. Douyin & Xiaohongshu Publishing Copy Formulas

- **Minimalist Poetic (Best Match)**: 6 to 14 Chinese characters, ending with a period (`。`), no exclamation marks or clickbait (e.g., `当纸鹤接住一阵风。`, `风起了，于是纸有了翅膀。`).
- **Emotional Resonance**: One gentle 1-sentence metaphor tying the motif to everyday feelings (e.g., `有些心事折成纸鹤，等风来就替你飞走了。`).
- **Bilingual Mirror**: Pair the exact on-screen English line with a 4 to 8 character Chinese translation.
- **Hashtags (Keep to 4-5 tags)**: Combine 1 palette tag (`#克莱因蓝` / `#极简白`), 2 aesthetic tags (`#视觉艺术` `#极简美学`), 1 mood tag (`#治愈系风景`), and 1 craft/motif tag (`#原创动画` / `#千纸鹤`).
