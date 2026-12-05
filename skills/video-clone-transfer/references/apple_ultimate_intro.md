# Standard Signature Intro Template (`AppleUltimate136Intro.tsx`)

Pure bright Apple Light Keynote 3-beat Magic Move intro (6.8s @ 60fps):
1. Beat 1 (0.0–1.8s): Apple Don't Blink 4-word light kinetic storm
2. Magic Move 1 + Beat 2 (1.8–4.0s): Full-screen answer shrinks into 5-layer zero-overlap 3D isometric architecture stack (with 6px 3D rim)
3. Magic Move 2 + Beat 3 (4.0–6.8s): Isometric layers flatten seamlessly into Apple Bento Grid cover with micro-icons & champagne shimmer

```tsx
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import {
  BODY,
  BRASS,
  BRASS_DARK,
  DISPLAY,
  MONO,
  PALETTE,
  clamp01,
  f,
  lerp,
  makeCubicBezier,
  ms,
  springAt,
} from "./codexMotion";

const appleOut = makeCubicBezier(0.16, 1.0, 0.3, 1.0);
const ease = (frame: number, s: number, dMs: number) => appleOut(clamp01((frame - f(s)) / ms(dMs)));

export interface AppleUltimateIntroProps {
  stormWords?: [string, string, string, string];
  layers?: { name: string; val: string; color: string; bg: string }[];
  bentoCards?: { tag: string; big: string; sub: string; color: string; bg: string; icon: "bars" | "ring" | "stack" | "vram" }[];
  eyebrow?: string;
  title?: string;
  subtitle?: string;
  withAudio?: boolean;
}

const DEFAULT_LAYERS = [
  { name: "01 · UI 对话表层", val: "「中国的首都是」→「北京」", color: PALETTE.emerald, bg: "#eaf7f1" },
  { name: "02 · BPE 分词层", val: "[14821, 9311, 42108, 1277]", color: PALETTE.cobalt, bg: "#eef5ff" },
  { name: "03 · RoPE + Attention", val: "Softmax(Q·Kᵀ / √d_k) · V", color: BRASS_DARK, bg: "#faf3e3" },
  { name: "04 · FFN (SwiGLU)", val: "激活事实知识神经元通路", color: PALETTE.ink, bg: "#ffffff" },
  { name: "05 · GPU KV Cache", val: "显存缓存历史 KV · O(N)", color: PALETTE.terracotta, bg: "#fdf0ea" },
];

const DEFAULT_BENTO: NonNullable<AppleUltimateIntroProps["bentoCards"]> = [
  { tag: "VOCAB LOGITS", big: "151,936", sub: "候选词同步打分", color: PALETTE.cobalt, bg: "#ffffff", icon: "bars" },
  { tag: "TOP-P LOCKED", big: "92.4%", sub: "「北京」概率冲顶", color: PALETTE.emerald, bg: "#eaf7f1", icon: "ring" },
  { tag: "TRANSFORMER", big: "32 ~ 80 层", sub: "残差流深度推理", color: BRASS_DARK, bg: "#faf3e3", icon: "stack" },
  { tag: "GPU KV CACHE", big: "O(N²) → O(N)", sub: "拿显存换十倍算力", color: PALETTE.terracotta, bg: "#fdf0ea", icon: "vram" },
];

const BentoMiniIcon: React.FC<{ kind: "bars" | "ring" | "stack" | "vram"; color: string; prog: number }> = ({ kind, color, prog }) => {
  if (kind === "bars") {
    return (
      <svg width={64} height={46} viewBox="0 0 64 46">
        {[16, 42, 26, 12].map((h, i) => (
          <rect key={i} x={4 + i * 15} y={44 - h * prog} width={10} height={h * prog} rx={3} fill={color} fillOpacity={i === 1 ? 0.95 : 0.35} />
        ))}
      </svg>
    );
  }
  if (kind === "ring") {
    const circ = 2 * Math.PI * 19;
    return (
      <svg width={50} height={50} viewBox="0 0 50 50">
        <circle cx={25} cy={25} r={19} fill="none" stroke={color} strokeOpacity={0.2} strokeWidth={5} />
        <circle
          cx={25}
          cy={25}
          r={19}
          fill="none"
          stroke={color}
          strokeWidth={5}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={circ * (1 - 0.924 * prog)}
          transform="rotate(-90 25 25)"
        />
      </svg>
    );
  }
  if (kind === "stack") {
    return (
      <svg width={60} height={48} viewBox="0 0 60 48">
        {[0, 1, 2].map((i) => (
          <rect
            key={i}
            x={8}
            y={8 + i * 11 * prog}
            width={44}
            height={8}
            rx={4}
            fill={color}
            fillOpacity={0.35 + i * 0.28}
          />
        ))}
      </svg>
    );
  }
  return (
    <svg width={68} height={44} viewBox="0 0 68 44">
      {[0, 1, 2, 3].map((i) => (
        <rect
          key={i}
          x={2 + i * 16}
          y={14}
          width={12}
          height={20}
          rx={3}
          fill={color}
          fillOpacity={i === 3 ? prog : 0.32}
          stroke={color}
          strokeWidth={1.2}
        />
      ))}
    </svg>
  );
};

export const AppleUltimate136Intro: React.FC<AppleUltimateIntroProps> = ({
  stormWords = ["「中国的首都是」", "0.5 秒", "15 万次打分", "「北京」"],
  layers = DEFAULT_LAYERS,
  bentoCards = DEFAULT_BENTO,
  eyebrow = "LLM INTERNALS · 深度原理拆解",
  title = "给大模型一句话，里面到底经历了什么？",
  subtitle = "从输入文字到屏幕吐字的完整工程解剖",
  withAudio = true,
}) => {
  const frame = useCurrentFrame();
  const tSec = frame / 60;

  // =========================================================================
  // BEAT 1 (0.0 .. 1.65s): 06 APPLE "DON'T BLINK" KINETIC STORM (Causal direct!)
  // =========================================================================
  const beats = [
    { start: 0.0, end: 0.48, text: stormWords[0], size: 144, bg: "#faf7f0", fg: "#1d1d1f" },
    { start: 0.48, end: 0.92, text: stormWords[1], size: 186, bg: "#eaf7f1", fg: PALETTE.emerald },
    { start: 0.92, end: 1.36, text: stormWords[2], size: 164, bg: "#eef5ff", fg: PALETTE.cobalt },
    { start: 1.36, end: 1.80, text: stormWords[3], size: 192, bg: PALETTE.emerald, fg: "#fffdf8" },
  ];
  const curStorm = beats.find((b) => tSec >= b.start && tSec < b.end);

  // Magic Move 1 (1.58s -> 2.15s): Green full-screen 「北京」 smoothly shrinks into Top Isometric Layer #1!
  const mm1 = ease(frame, 1.58, 560);
  // Isometric 5-layer explosion (1.92s -> 2.85s)
  const explodeP = ease(frame, 1.92, 860);
  // Magic Move 2 (3.70s -> 4.30s): Isometric layers flatten (rotateX/Z -> 0) and glide into Bento Grid!
  const mm2 = ease(frame, 3.70, 620);

  const bentoIn = ease(frame, 3.95, 620);
  const shimmerX = lerp(-360, 1750, clamp01((tSec - 4.85) / 1.15));

  return (
    <AbsoluteFill style={{ backgroundColor: curStorm && mm1 < 0.05 ? curStorm.bg : "#f5f1e8", overflow: "hidden" }}>
      {withAudio && <Audio src={staticFile("audio/apple_136_ultimate_68s.wav")} />}

      {/* Warm parchment grain active as soon as Magic Move 1 reveals the canvas */}
      {(!curStorm || mm1 > 0.02) && (
        <Img
          src={staticFile("images/parchment_bg.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.38, mixBlendMode: "multiply" }}
        />
      )}

      {/* =====================================================================
          BEAT 1: FIRST 3 STORM WORDS (0.0 .. 1.36s)
         ===================================================================== */}
      {curStorm && tSec < 1.36 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: DISPLAY,
            fontSize: curStorm.size,
            fontWeight: 700,
            color: curStorm.fg,
            letterSpacing: "4px",
            transform: `scale(${lerp(0.86, 1.04, springAt(frame, f(curStorm.start))).toFixed(3)})`,
          }}
        >
          {curStorm.text}
        </div>
      )}

      {/* MAGIC MOVE 1 BRIDGE (1.36 .. 1.98s): Full-screen Green 「北京」 shrinks seamlessly into Layer 01 */}
      {tSec >= 1.36 && tSec < 2.02 && (
        <div
          style={{
            position: "absolute",
            left: lerp(0, 240, mm1),
            top: lerp(0, 140, mm1),
            width: lerp(1920, 600, mm1),
            height: lerp(1080, 144, mm1),
            borderRadius: lerp(0, 22, mm1),
            backgroundColor: PALETTE.emerald,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: DISPLAY,
            fontSize: lerp(192, 42, mm1),
            fontWeight: 700,
            color: "#fffdf8",
            opacity: clamp01(1 - Math.max(0, (tSec - 1.82) / 0.18)),
            transform: `perspective(1400px) rotateX(${lerp(0, 44, mm1)}deg) rotateZ(${lerp(0, -20, mm1)}deg)`,
            zIndex: 30,
          }}
        >
          {stormWords[3]}
        </div>
      )}

      {/* =====================================================================
          BEAT 2: ZERO-OVERLAP 3D ISOMETRIC 5-LAYER DISSECTION + MAGIC MOVE 2
         ===================================================================== */}
      {tSec >= 1.82 && mm2 < 0.98 && (
        <div style={{ position: "absolute", inset: 0, opacity: 1 - Math.pow(mm2, 1.8) }}>
          {/* Left: 5 Thin Hardware-Grade Isometric Chips (Zero Text Overlap! 6px 3D rim!) */}
          <div style={{ position: "absolute", left: 130, top: 0, width: 840, height: 1080 }}>
            {layers.map((l, idx) => {
              const targetY = 124 + idx * 164; // Generous 164px pitch vs 136px height -> ZERO OVERLAP!
              const cy = lerp(140, targetY, explodeP);
              const rx = lerp(44, 0, mm2);
              const rz = lerp(-20, 0, mm2);
              const tx = lerp(0, idx === 0 ? 120 : (idx - 2) * 140, mm2);
              const ty = lerp(0, idx === 0 ? -40 : 120, mm2);
              return (
                <div
                  key={l.name}
                  style={{
                    position: "absolute",
                    left: 110,
                    top: cy,
                    width: 600,
                    height: 136,
                    borderRadius: 20,
                    backgroundColor: l.bg,
                    border: `2.2px solid ${l.color}`,
                    borderBottom: `8px solid ${l.color}`,
                    boxShadow: "0 18px 36px rgba(28,25,23,0.11)",
                    transform: `translate(${tx}px, ${ty}px) perspective(1400px) rotateX(${rx}deg) rotateZ(${rz}deg)`,
                    padding: "18px 30px",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    zIndex: 20 - idx,
                    opacity: idx === 0 ? 1 : clamp01(explodeP * 2.2),
                  }}
                >
                  <div style={{ fontFamily: MONO, fontSize: 17, fontWeight: 700, color: l.color, letterSpacing: "1px" }}>
                    {l.name}
                  </div>
                  <div style={{ fontFamily: MONO, fontSize: 25, fontWeight: 700, color: PALETTE.ink }}>
                    {l.val}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Right: Crisp Apple Spec Callout */}
          <div
            style={{
              position: "absolute",
              left: 980,
              right: 110,
              top: 0,
              bottom: 0,
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              opacity: explodeP * (1 - mm2),
              transform: `translateX(${lerp(40, 0, explodeP)}px)`,
            }}
          >
            <div style={{ fontFamily: MONO, fontSize: 18, fontWeight: 700, color: PALETTE.emerald, letterSpacing: "3.5px" }}>
              5-LAYER DISSECTION
            </div>
            <div style={{ fontFamily: DISPLAY, fontSize: 74, fontWeight: 700, color: "#1d1d1f", lineHeight: 1.2, marginTop: 18 }}>
              拆开「北京」背后
              <br />
              的五层核心架构
            </div>
            <div style={{ width: 380, height: 3, backgroundColor: PALETTE.emerald, marginTop: 28 }} />
            <div style={{ fontFamily: BODY, fontSize: 26, fontWeight: 600, color: PALETTE.inkMuted, marginTop: 20 }}>
              每一步都是严密的矩阵与概率演算
            </div>
          </div>
        </div>
      )}

      {/* =====================================================================
          BEAT 3: APPLE BENTO GRID SIGNATURE COVER WITH MICRO VISUAL ICONS
         ===================================================================== */}
      {tSec >= 3.85 && (
        <div
          style={{
            position: "absolute",
            left: 120,
            right: 120,
            top: 96,
            bottom: 96,
            display: "flex",
            flexDirection: "column",
            gap: 28,
            opacity: bentoIn,
          }}
        >
          {/* Top Hero Bento Card */}
          <div
            style={{
              flex: 1.32,
              borderRadius: 36,
              backgroundColor: "#ffffff",
              border: "1.5px solid rgba(28,25,23,0.08)",
              boxShadow: "0 28px 70px rgba(28,25,23,0.08)",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              position: "relative",
              overflow: "hidden",
              transform: `translateY(${lerp(-28, 0, bentoIn)}px) scale(${lerp(0.95, 1.0, bentoIn).toFixed(3)})`,
            }}
          >
            <div
              style={{
                padding: "8px 24px",
                borderRadius: 999,
                backgroundColor: "#1d1d1f",
                color: "#ffe08a",
                fontFamily: MONO,
                fontSize: 15,
                fontWeight: 700,
                letterSpacing: "3px",
                marginBottom: 24,
              }}
            >
              {eyebrow}
            </div>
            <div style={{ fontFamily: DISPLAY, fontSize: 82, fontWeight: 700, color: "#1d1d1f", letterSpacing: "2px" }}>
              {title}
            </div>
            <div style={{ fontFamily: BODY, fontSize: 28, fontWeight: 600, color: BRASS_DARK, marginTop: 18 }}>
              {subtitle}
            </div>
            <div
              style={{
                position: "absolute",
                top: 0,
                bottom: 0,
                left: shimmerX,
                width: 200,
                background: "linear-gradient(90deg, transparent, rgba(255,236,185,0.55), transparent)",
                transform: "skewX(-22deg)",
                pointerEvents: "none",
              }}
            />
          </div>

          {/* Bottom Row: 4 Rich Apple Bento Spec Tiles with Micro Visuals */}
          <div style={{ flex: 0.98, display: "flex", gap: 28 }}>
            {bentoCards.map((c, idx) => {
              const p = ease(frame, 4.0 + idx * 0.08, 620);
              return (
                <div
                  key={c.tag}
                  style={{
                    flex: 1,
                    borderRadius: 30,
                    backgroundColor: c.bg,
                    border: "1.5px solid rgba(28,25,23,0.08)",
                    boxShadow: "0 18px 44px rgba(28,25,23,0.06)",
                    padding: "28px 32px",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    opacity: p,
                    transform: `translateY(${lerp(36, 0, p)}px) scale(${lerp(0.93, 1.0, p).toFixed(3)})`,
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontFamily: MONO, fontSize: 14.5, fontWeight: 700, color: c.color, letterSpacing: "1.5px" }}>
                      {c.tag}
                    </span>
                    <BentoMiniIcon kind={c.icon} color={c.color} prog={p} />
                  </div>
                  <div style={{ fontFamily: MONO, fontSize: 44, fontWeight: 700, color: c.color }}>
                    {c.big}
                  </div>
                  <div style={{ fontFamily: DISPLAY, fontSize: 23, fontWeight: 700, color: PALETTE.ink }}>
                    {c.sub}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

```
