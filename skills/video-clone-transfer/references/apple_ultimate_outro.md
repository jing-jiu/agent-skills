# Universal Apple Editorial References & Bookend Outro (`CodexUltimateOutro`, 7.0s @ 60fps)

Standard Archetype D v2.5 closing sequence matching `AppleUltimate136Intro`:
- **Beat 1 (0.0–1.75s)**: 5-layer 3D isometric chip reverses & collapses shut with a crisp 1-line punchline.
- **Beat 2 (1.55–7.0s)**: Single thin vertical brass hairline dividing the warm-parchment stage:
  - **Left**: Minimal episode colophon + curiosity hook question (`NEXT QUESTION`) + sleek full-width glass recommendation card + clean hairline footer (`点赞 · 收藏 · 关注不迷路`, NO clunky circular buttons or emojis).
  - **Right**: Smooth feathered-mask cinema roll of verified primary papers / source repos + production colophon.

```tsx
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import {
  BODY,
  BRASS,
  BRASS_DARK,
  CODEX_FPS,
  DISPLAY,
  MONO,
  PALETTE,
  clamp01,
  enterRange,
  f,
  lerp,
  morphRange,
  ms,
} from "./codexMotion";

export interface UltimateRefItem {
  num: string;
  title: string;
  authors: string;
  note: string;
}

export interface UltimateOutroProps {
  /** 5 short labels for the 3D bookend chip layers closing shut */
  chipLayers: { c: string; label: string }[];
  /** Top layer label when chip closes */
  chipClosedLabel: string;
  /** 1-line punchline below closing 3D chip */
  closingPunchline: string;
  /** Left colophon kicker & title */
  episodeKicker: string;
  episodeTitleLine1: string;
  episodeTitleLine2: string;
  /** Plan B curiosity hook question */
  hookKicker: string;
  hookLine1: string;
  hookHighlight: string;
  hookLine2: string;
  /** Plan C compact platform recommendation slot */
  recBadge: string;
  recTitle: string;
  recSub: string;
  /** Plan A rolling cinema references */
  references: UltimateRefItem[];
}

/**
 * Finalized Universal Outro (7.0s = 420 frames @ 60fps)
 * Master: Plan A (Apple 3D Bookend Close + Feathered Cinema References Roll)
 * Fused with: Plan B (Hairline Vertical Split + Curiosity Hook) & Plan C (Compact End-Screen Slot + Brass Follow Seal)
 */
export const CodexUltimateOutro: React.FC<UltimateOutroProps> = ({
  chipLayers,
  chipClosedLabel,
  closingPunchline,
  episodeKicker,
  episodeTitleLine1,
  episodeTitleLine2,
  hookKicker,
  hookLine1,
  hookHighlight,
  hookLine2,
  recBadge,
  recTitle,
  recSub,
  references,
}) => {
  const frame = useCurrentFrame();
  const tSec = frame / CODEX_FPS;

  // Beat 1 (0.0 .. 1.75s): 5-layer 3D isometric chip collapses shut smoothly
  const closeP = morphRange(frame, f(0.12), ms(920));
  const chipFade = 1 - morphRange(frame, f(1.38), ms(400));

  // Beat 2 (1.55 .. 7.0s): Asymmetric editorial split + cinema roll
  const mainIn = enterRange(frame, f(1.55), ms(500));
  const dividerH = 820 * morphRange(frame, f(1.65), ms(560));
  const rollY = lerp(220, -350, clamp01((tSec - 1.55) / 5.45));

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(145deg, #fbf8f1 0%, #f1e9da 100%)",
        overflow: "hidden",
      }}
    >
      {/* BEAT 1 (0.0 .. 1.78s): Apple 3D Chip Bookend Close */}
      {chipFade > 0.01 && (
        <AbsoluteFill
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: chipFade,
            perspective: 1400,
          }}
        >
          <div
            style={{
              position: "relative",
              width: 480,
              height: 360,
              transformStyle: "preserve-3d",
              transform: `rotateX(${lerp(54, 62, closeP)}deg) rotateZ(${lerp(-28, -32, closeP)}deg) scale(${lerp(1, 0.86, closeP)})`,
            }}
          >
            {chipLayers.map((ly, i) => {
              const spread = lerp(42, 6, closeP);
              const tz = (2 - i) * spread;
              return (
                <div
                  key={ly.label}
                  style={{
                    position: "absolute",
                    left: 60,
                    top: 110,
                    width: 360,
                    height: 110,
                    borderRadius: 20,
                    backgroundColor: "#fffdf8",
                    border: `2px solid ${ly.c}`,
                    borderBottom: `8px solid ${ly.c}`,
                    transform: `translateZ(${tz}px)`,
                    boxShadow: "0 18px 36px rgba(31,29,26,0.10)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontFamily: MONO,
                    fontSize: 18,
                    fontWeight: 700,
                    color: ly.c,
                  }}
                >
                  {i === 0 ? chipClosedLabel : ly.label}
                </div>
              );
            })}
          </div>
          <div
            style={{
              position: "absolute",
              bottom: 188,
              fontFamily: DISPLAY,
              fontSize: 38,
              color: PALETTE.ink,
              opacity: enterRange(frame, f(0.42), ms(420)),
              letterSpacing: "0.04em",
            }}
          >
            {closingPunchline}
          </div>
        </AbsoluteFill>
      )}

      {/* BEAT 2 (1.55 .. 7.0s): Plan A Master + Plan B Hook + Plan C Compact Slot */}
      {tSec >= 1.48 && (
        <AbsoluteFill style={{ opacity: mainIn }}>
          {/* Ultra-thin vertical brass hairline (from Plan B) */}
          <div
            style={{
              position: "absolute",
              left: 980,
              top: 130,
              width: 1.5,
              height: dividerH,
              backgroundColor: "rgba(133,96,32,0.34)",
            }}
          />

          {/* LEFT COLUMN (x=108..920): Minimal Colophon + Curiosity Hook + Compact End-Screen Slot */}
          <div style={{ position: "absolute", left: 108, top: 132, width: 812 }}>
            {/* Top: Minimal Episode Colophon (Plan A) */}
            <div style={{ fontFamily: MONO, fontSize: 14, fontWeight: 700, color: BRASS_DARK, letterSpacing: "0.14em" }}>
              {episodeKicker}
            </div>
            <div style={{ fontFamily: DISPLAY, fontSize: 44, color: PALETTE.ink, marginTop: 12, lineHeight: 1.2 }}>
              {episodeTitleLine1} · <span style={{ color: BRASS_DARK }}>{episodeTitleLine2}</span>
            </div>

            <div style={{ width: 64, height: 2, backgroundColor: BRASS, margin: "28px 0 32px" }} />

            {/* Middle: Sharp Next-Episode Curiosity Hook (Plan B) */}
            <div
              style={{
                opacity: enterRange(frame, f(1.85), ms(440)),
                transform: `translateY(${lerp(12, 0, enterRange(frame, f(1.85), ms(440))).toFixed(1)}px)`,
              }}
            >
              <div style={{ fontFamily: MONO, fontSize: 13.5, fontWeight: 700, color: PALETTE.terracotta, letterSpacing: "0.14em" }}>
                {hookKicker}
              </div>
              <div style={{ fontFamily: DISPLAY, fontSize: 38, color: PALETTE.ink, lineHeight: 1.35, marginTop: 14 }}>
                {hookLine1}
                <br />
                <span style={{ color: PALETTE.emerald }}>{hookHighlight}</span>
                {hookLine2}
              </div>
            </div>

            {/* Bottom: Sleek Full-Width Apple Glass Recommendation Card (No clunky circle button!) */}
            <div
              style={{
                marginTop: 68,
                padding: "26px 32px",
                borderRadius: 20,
                backgroundColor: "rgba(255,253,248,0.88)",
                border: "1px solid rgba(133,96,32,0.22)",
                boxShadow: "0 16px 38px rgba(31,29,26,0.055)",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 24,
                opacity: enterRange(frame, f(2.2), ms(480)),
                transform: `translateY(${lerp(14, 0, enterRange(frame, f(2.2), ms(480))).toFixed(1)}px)`,
              }}
            >
              <div>
                <div style={{ fontFamily: MONO, fontSize: 13, fontWeight: 700, color: PALETTE.emerald, letterSpacing: "0.1em" }}>
                  {recBadge}
                </div>
                <div style={{ fontFamily: DISPLAY, fontSize: 27, color: PALETTE.ink, marginTop: 10 }}>
                  {recTitle}
                </div>
                <div style={{ fontFamily: BODY, fontSize: 16, color: PALETTE.inkMuted, marginTop: 6 }}>
                  {recSub}
                </div>
              </div>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 999,
                  backgroundColor: PALETTE.emeraldSoft,
                  color: PALETTE.emerald,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontFamily: MONO,
                  fontSize: 20,
                  fontWeight: 700,
                  flexShrink: 0,
                }}
              >
                →
              </div>
            </div>

            {/* Clean Apple-Style Hairline Footer Action Strip (Zero emojis, zero clunky badges) */}
            <div
              style={{
                marginTop: 40,
                paddingTop: 22,
                borderTop: "1px solid rgba(133,96,32,0.20)",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                opacity: enterRange(frame, f(2.45), ms(440)),
                fontFamily: MONO,
                fontSize: 14,
                fontWeight: 700,
                color: PALETTE.inkMuted,
                letterSpacing: "0.06em",
              }}
            >
              <span style={{ color: BRASS_DARK }}>CODEX ARCHITECT · 硬核原理系列</span>
              <span>点赞 · 收藏 · 关注不迷路</span>
            </div>
          </div>

          {/* RIGHT COLUMN (x=1044..1812): Plan A Feathered Cinema Credits Roll */}
          <div
            style={{
              position: "absolute",
              left: 1044,
              right: 108,
              top: 112,
              bottom: 112,
              overflow: "hidden",
              WebkitMaskImage: "linear-gradient(to bottom, transparent 0%, black 16%, black 84%, transparent 100%)",
              maskImage: "linear-gradient(to bottom, transparent 0%, black 16%, black 84%, transparent 100%)",
            }}
          >
            <div style={{ transform: `translateY(${rollY.toFixed(1)}px)` }}>
              <div
                style={{
                  fontFamily: MONO,
                  fontSize: 14,
                  fontWeight: 700,
                  color: BRASS_DARK,
                  letterSpacing: "0.18em",
                  marginBottom: 34,
                }}
              >
                REFERENCES & PRIMARY PAPERS · 参考文献
              </div>

              {references.map((r) => (
                <div key={r.num} style={{ marginBottom: 42 }}>
                  <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
                    <span style={{ fontFamily: MONO, fontSize: 15, fontWeight: 700, color: PALETTE.emerald }}>{r.num}</span>
                    <span style={{ fontFamily: DISPLAY, fontSize: 28, color: PALETTE.ink }}>{r.title}</span>
                  </div>
                  <div style={{ fontFamily: MONO, fontSize: 14.5, color: BRASS_DARK, marginTop: 7, paddingLeft: 34 }}>
                    {r.authors}
                  </div>
                  <div style={{ fontFamily: BODY, fontSize: 16.5, color: PALETTE.inkMuted, marginTop: 4, paddingLeft: 34 }}>
                    {r.note}
                  </div>
                </div>
              ))}

              <div style={{ width: "100%", height: 1, backgroundColor: "rgba(133,96,32,0.22)", margin: "40px 0 32px" }} />

              <div
                style={{
                  fontFamily: MONO,
                  fontSize: 14,
                  fontWeight: 700,
                  color: BRASS_DARK,
                  letterSpacing: "0.18em",
                  marginBottom: 20,
                }}
              >
                PRODUCTION · 制作信息
              </div>
              <div style={{ fontFamily: MONO, fontSize: 15.5, color: PALETTE.inkMuted, lineHeight: 2.0 }}>
                VISUAL ENGINE · 60FPS CODE-DRIVEN MOTION GRAPHICS
                <br />
                VOICEOVER · CODEX ARCHITECT (1.0× NATURAL CADENCE)
                <br />
                AUDIT · PRIMARY PAPERS & SOURCE CODE VERIFIED
              </div>
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/** Preset: LLM Part 2 (生成篇) */
export const UltimateOutroLlmPart2: React.FC = () => (
  <CodexUltimateOutro
    chipLayers={[
      { c: "#0f766e", label: "01 · LM HEAD" },
      { c: "#2563eb", label: "02 · SOFTMAX" },
      { c: "#9a6b1f", label: "03 · TOP-P" },
      { c: "#c85a32", label: "04 · LOOP" },
      { c: "#1f1d1a", label: "05 · KV CACHE" },
    ]}
    chipClosedLabel="LLM GENERATION · 闭环完成"
    closingPunchline="151,936 次打分，只为下一个字。"
    episodeKicker="EP.02 · LLM GENERATION"
    episodeTitleLine1="大模型底层原理"
    episodeTitleLine2="下集 · 生成篇"
    hookKicker="NEXT QUESTION · 留给你一个思考题"
    hookLine1="如果把对话拉长到 100 万字，"
    hookHighlight="KV Cache"
    hookLine2=" 怎么才不把显存吃爆？"
    recBadge="← 推荐回看 · 上集"
    recTitle="大模型底层原理 · 上集（理解篇）"
    recSub="分词 · RoPE 旋转位置编码 · Self-Attention 与 FFN 知识检索"
    references={[
      {
        num: "01",
        title: "Attention Is All You Need",
        authors: "Vaswani et al. · NeurIPS 2017",
        note: "Transformer Architecture & Causal Attention Mask",
      },
      {
        num: "02",
        title: "The Curious Case of Neural Text Degeneration",
        authors: "Holtzman et al. · ICLR 2020",
        note: "Nucleus Sampling (Top-P) & Long-Tail Truncation",
      },
      {
        num: "03",
        title: "Efficiently Scaling Transformer Inference",
        authors: "Pope et al. · MLSys 2023",
        note: "Prefill / Decode Split & KV Cache Memory Analysis",
      },
      {
        num: "04",
        title: "Qwen2.5 Technical Report & vLLM",
        authors: "Qwen Team · Kwon et al. · 2023–2024",
        note: "151,936-Token LM Head & PagedAttention",
      },
    ]}
  />
);

```
