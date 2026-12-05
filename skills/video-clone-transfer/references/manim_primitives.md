# v3.3 Animation Parameter Lock & Manim-Style Primitives (`ManimPrimitives.tsx`)

本模板为 EP.01 / EP.02 / EP.03 实战验证通过的 **60fps Apple 动效曲线 + v3.3 三档纸上手绘生长原语** 唯一标准源，新建项目直接复用，禁止回退旧版 `slice()` 打字机。

## 1. 核心动效参数锁定表（60fps）

| 模块 | 参数名 / 档位 | 精确数值与行为 |
| :--- | :--- | :--- |
| **Apple 缓动曲线** | `appleEnter`（入场 / 描边） | `cubic-bezier(0.23, 1.0, 0.32, 1.0)` |
| **Apple 缓动曲线** | `appleMorph`（变形 / 移焦） | `cubic-bezier(0.65, 0.0, 0.35, 1.0)` |
| **Apple 缓动曲线** | `appleSheet`（切场 / 面板） | `cubic-bezier(0.32, 0.72, 0.0, 1.0)` |
| **SwiftUI 物理弹簧** | `SPRING_CARD` / `SNAPPY` / `GENTLE` | `stiffness: 380 / 420 / 260`，`damping: 30 / 32 / 26`，`mass: 1` |
| **手绘文字 `RevealText`** | `pace="fast"`（小标签 `<=17px`） | `240–380ms`（`16ms/字`），描边 `0.9px`，`charWindow=0.38` |
| **手绘文字 `RevealText`** | `pace="normal"`（正文 / 说明） | `460–640ms`（`30ms/字`），描边 `1.15–1.55px`，逐字 `<tspan>` 先走 `72%` 描边、再从 `36%` 起灌实色 |
| **手绘文字 `RevealText`** | `pace="hero"`（大标题 `>=46px` / 公式 / 痛点） | `860–1180ms`（`52ms/字`），描边 `2.15px`，仪式感笔迹灌墨 |
| **手绘卡片 `EditorialCard`** | `fast` / `normal` / `hero` | 绕框 `340ms` / `540ms` / `880ms`；进度 `45%` 时起灌 `#fffdf8` 底色（`220–340ms`）；`normal`/`hero` 附带实时笔尖光点（芯 `2.8/3.6px` + 晕 `6/8px`）；严禁左侧竖线 |
| **矢量线框 `DrawRect` / `DrawPath`** | 默认描边时长 | `DrawRect` `520ms`（延迟 `180ms` 灌底色 `340ms`）；`DrawPath` `480ms`（`pathLength={1000}`） |
| **渐进让位 `BeatGroup`** | 入场 / 退让 | 入场 `400ms`（三次方缓出 + `slideY: 14px`）；`demoteSec` 后 `24 帧 (400ms)` 平滑压暗至 `opacity: 0.42` |
| **镜头微推拉 `SlowCameraRig`** | 缩放上限 | 单镜全程极缓推拉 `scale: 1.00 → 1.025`（上限 `2.5%`）；顶部 Header 与底部 `FormulaRail` 必须置于外部保持静止 |
| **连续数据流** | 硬件总线 / 循环传输 | `>= 3` 组错峰胶囊 + `Math.sin(phase * Math.PI)` 两端正弦渐显渐隐（严禁单胶囊 `% 1` 硬跳帧） |

## 2. 字体与配色底座（`shared.tsx`，禁带点零等宽字体）

```tsx
export const DISPLAY = "'Smiley Sans', 'Noto Sans CJK SC', sans-serif";
export const BODY = "'Noto Sans CJK SC', 'PingFang SC', sans-serif";
export const MONO = "'Inter', 'Noto Sans CJK SC', 'DejaVu Sans', sans-serif";

export const PALETTE = {
  bg: "#efe6d6",
  card: "#fcfaf5",
  cardWarm: "#f6efe0",
  border: "#cbbca4",
  ink: "#231f1b",
  inkMuted: "#6c6155",
  emerald: "#1f7a5a",
  emeraldLight: "#2e9d76",
  emeraldSoft: "#e4f2eb",
  terracotta: "#c85a32",
  terracottaSoft: "#fbece6",
  cobalt: "#2f5fa8",
  cobaltSoft: "#e7effa",
  amber: "#b58938",
  amberSoft: "#f6edd9",
  strokeWarm: "#3c342d",
};
```

## 3. 核心缓动与弹簧定义（`codexMotion.tsx`）

```tsx
export const CODEX_FPS = 60;
export const appleEnter = makeCubicBezier(0.23, 1.0, 0.32, 1.0);
export const appleMorph = makeCubicBezier(0.65, 0.0, 0.35, 1.0);
export const appleSheet = makeCubicBezier(0.32, 0.72, 0.0, 1.0);

export const SPRING_CARD = { stiffness: 380, damping: 30, mass: 1 };
export const SPRING_SNAPPY = { stiffness: 420, damping: 32, mass: 1 };
export const SPRING_GENTLE = { stiffness: 260, damping: 26, mass: 1 };
```

## 4. v3.3 完整可复用原语源码（`ManimPrimitives.tsx`）

```tsx
import React from "react";
import { BRASS_DARK, BRASS_SOFT, MONO, PALETTE, clamp01, enterRange, f, lerp, ms } from "./codexMotion";

/**
 * Manim-style SVG stroke draw-on rectangle.
 */
export const DrawRect: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  rx?: number;
  fill?: string;
  stroke: string;
  strokeWidth?: number;
  frame: number;
  startSec: number;
  durMs?: number;
  fillDelayMs?: number;
  dashed?: string;
}> = ({
  x,
  y,
  w,
  h,
  rx = 16,
  fill = "#fffdf8",
  stroke,
  strokeWidth = 2.4,
  frame,
  startSec,
  durMs = 520,
  fillDelayMs = 180,
  dashed,
}) => {
  const drawP = enterRange(frame, f(startSec), ms(durMs));
  const fillP = enterRange(frame, f(startSec) + ms(fillDelayMs), ms(340));
  if (drawP <= 0.005) return null;

  return (
    <g>
      {fill !== "none" && (
        <rect x={x} y={y} width={w} height={h} rx={rx} fill={fill} fillOpacity={fillP} />
      )}
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx={rx}
        fill="none"
        stroke={stroke}
        strokeWidth={strokeWidth}
        pathLength={1000}
        strokeDasharray={dashed ? dashed : "1000"}
        strokeDashoffset={lerp(1000, 0, drawP)}
        strokeLinecap="round"
      />
    </g>
  );
};

/**
 * Manim-style SVG path draw-on (arrows, curves, dividers).
 */
export const DrawPath: React.FC<{
  d: string;
  stroke: string;
  strokeWidth?: number;
  frame: number;
  startSec: number;
  durMs?: number;
  dashed?: boolean;
}> = ({ d, stroke, strokeWidth = 3, frame, startSec, durMs = 480, dashed = false }) => {
  const p = enterRange(frame, f(startSec), ms(durMs));
  if (p <= 0.005) return null;
  return (
    <path
      d={d}
      fill="none"
      stroke={stroke}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      pathLength={1000}
      strokeDasharray={dashed ? "16 10" : "1000"}
      strokeDashoffset={lerp(1000, 0, p)}
      opacity={dashed ? p : 1}
    />
  );
};

/**
 * Fast dynamic text reveal synced to SVG draw duration (320-500ms).
 */
export type DrawPace = "fast" | "normal" | "hero";

export const RevealText: React.FC<{
  text: string;
  x: number;
  y: number;
  frame: number;
  startSec: number;
  durMs?: number;
  pace?: DrawPace;
  mode?: "type" | "wipe";
  fontFamily: string;
  fontSize: number;
  fontWeight?: number;
  fill: string;
  textAnchor?: "start" | "middle" | "end";
  letterSpacing?: string;
}> = ({
  text,
  x,
  y,
  frame,
  startSec,
  durMs,
  pace,
  fontFamily,
  fontSize,
  fontWeight = 700,
  fill,
  textAnchor = "start",
  letterSpacing,
}) => {
  // Smart 3-tier tempo: fast (260-380ms) for small labels, normal (480-640ms) for body, hero (860-1180ms) for headlines/key formulas
  const resolvedPace: DrawPace = pace ?? (fontSize <= 17 ? "fast" : fontSize >= 46 ? "hero" : "normal");
  const defaultMs =
    resolvedPace === "fast"
      ? Math.min(380, Math.max(240, text.length * 16))
      : resolvedPace === "hero"
      ? Math.min(1180, Math.max(860, text.length * 52))
      : Math.min(640, Math.max(460, text.length * 30));
  const effectiveDurMs = durMs !== undefined && pace === undefined ? durMs : defaultMs;

  const rawP = enterRange(frame, f(startSec), ms(effectiveDurMs));
  if (rawP <= 0.005) return null;

  if (rawP >= 0.995) {
    return (
      <text
        x={x}
        y={y}
        textAnchor={textAnchor}
        fontFamily={fontFamily}
        fontSize={fontSize}
        fontWeight={fontWeight}
        fill={fill}
        letterSpacing={letterSpacing}
      >
        {text}
      </text>
    );
  }

  const chars = Array.from(text);
  const n = Math.max(1, chars.length);
  const charWindow = resolvedPace === "fast" ? 0.38 : Math.max(0.24, Math.min(0.45, 2.6 / Math.max(3, n)));
  const staggerSpan = Math.max(0.01, 1 - charWindow);
  const dash = Math.round(fontSize * 7.5);
  const baseStrokeW = fontSize >= 56 ? 2.15 : fontSize >= 30 ? 1.55 : resolvedPace === "fast" ? 0.9 : 1.15;

  return (
    <text
      x={x}
      y={y}
      textAnchor={textAnchor}
      fontFamily={fontFamily}
      fontSize={fontSize}
      fontWeight={fontWeight}
      letterSpacing={letterSpacing}
    >
      {chars.map((ch, idx) => {
        const chStart = n === 1 ? 0 : (idx / (n - 1)) * staggerSpan;
        const localP = clamp01((rawP - chStart) / charWindow);
        if (localP <= 0.005) {
          return (
            <tspan key={idx} fill="transparent" stroke="transparent">
              {ch}
            </tspan>
          );
        }
        const strokeP = clamp01(localP / 0.72);
        const fillP = clamp01((localP - 0.36) / 0.64);
        const sw = baseStrokeW * (1 - fillP * 0.92);
        return (
          <tspan
            key={idx}
            fill={fill}
            fillOpacity={fillP.toFixed(3)}
            stroke={sw > 0.06 ? fill : "none"}
            strokeWidth={sw.toFixed(2)}
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray={dash}
            strokeDashoffset={(dash * (1 - strokeP)).toFixed(1)}
          >
            {ch}
          </tspan>
        );
      })}
    </text>
  );
};

/**
 * v3.2 Auto-Fit Persistent Bottom Formula Rail (HUD layer, outside SlowCameraRig).
 * Automatically expands pill width (up to 1560px) and scales font size to guarantee ZERO overflow.
 */
export const FormulaRail: React.FC<{
  formula: string;
  tag: string;
  plainNote?: string;
  accent?: string;
  frame: number;
  transitionStartSec: number;
}> = ({ formula, tag, plainNote, accent = PALETTE.cobalt, frame, transitionStartSec }) => {
  const inP = enterRange(frame, f(transitionStartSec), ms(480));
  if (inP <= 0.005) return null;

  // Estimate visual width in monospace units (CJK ~ 1.85, ASCII ~ 1.0)
  const visualUnits = Array.from(formula).reduce((acc, ch) => acc + (ch.charCodeAt(0) > 127 ? 1.85 : 1.0), 0);
  const tagBoxW = 178;
  const textStartX = 216;
  const rightPad = 40;
  const baseFontSize = 21.5;
  const desiredTextW = visualUnits * 14.2;
  const pillW = Math.max(1060, Math.min(1560, Math.ceil(textStartX + desiredTextW + rightPad)));
  const maxTextW = pillW - textStartX - rightPad;
  const fontSize = desiredTextW > maxTextW ? Math.max(16, Number((baseFontSize * (maxTextW / desiredTextW)).toFixed(1))) : baseFontSize;
  const originX = Math.round((1920 - pillW) / 2);

  return (
    <g transform={`translate(${originX}, 824)`}>
      {/* Subtle ambient shadow matching EditorialCard */}
      <rect x={0} y={6} width={pillW} height={68} rx={18} fill="#1f1d1a" fillOpacity={0.055 * inP} />
      <DrawRect
        x={0}
        y={0}
        w={pillW}
        h={68}
        rx={18}
        fill="#fffdf8"
        stroke={accent}
        strokeWidth={1.6}
        frame={frame}
        startSec={Math.max(0, transitionStartSec - 0.05)}
        durMs={460}
        fillDelayMs={100}
      />
      <rect x={16} y={15} width={tagBoxW} height={38} rx={11} fill={BRASS_SOFT} stroke={accent} strokeOpacity={0.45} strokeWidth={1.2} />
      <text x={16 + tagBoxW / 2} y={39} textAnchor="middle" fontFamily={MONO} fontSize={13.5} fontWeight={700} fill={accent}>
        {tag}
      </text>
      <RevealText
        text={formula}
        x={textStartX}
        y={42}
        frame={frame}
        startSec={transitionStartSec + 0.06}
        pace="hero"
        fontFamily={MONO}
        fontSize={fontSize}
        fontWeight={700}
        fill={PALETTE.ink}
      />
      {plainNote && (
        <text
          x={pillW / 2}
          y={-14}
          textAnchor="middle"
          fontFamily="Smiley Sans, Noto Sans CJK SC, sans-serif"
          fontSize={22}
          fontWeight={700}
          fill={BRASS_DARK}
          opacity={clamp01(inP)}
        >
          {plainNote}
        </text>
      )}
    </g>
  );
};

/** v3.0 G3 Progressive Reveal + Demote Wrapper (strictly hidden before startSec; gently recedes at demoteSec) */
export const BeatGroup: React.FC<{
  frame: number;
  startSec: number;
  demoteSec?: number;
  demotedOpacity?: number;
  slideY?: number;
  durMs?: number;
  transform?: string;
  children: React.ReactNode;
}> = ({
  frame,
  startSec,
  demoteSec,
  demotedOpacity = 0.42,
  slideY = 14,
  durMs = 400,
  transform,
  children,
}) => {
  const tSec = frame / 60;
  if (tSec < startSec - 0.02) return null;
  const inP = clamp01((frame - startSec * 60) / Math.max(1, (durMs / 1000) * 60));
  const easeIn = 1 - Math.pow(1 - inP, 3);
  let op = easeIn;
  if (demoteSec !== undefined && tSec >= demoteSec) {
    const dmP = clamp01((frame - demoteSec * 60) / 24);
    op = easeIn * (1 - dmP * (1 - demotedOpacity));
  }
  const dy = (1 - easeIn) * slideY;
  const tf = transform ? `${transform} translate(0, ${dy.toFixed(1)})` : `translate(0, ${dy.toFixed(1)})`;
  return (
    <g opacity={op.toFixed(3)} transform={tf}>
      {children}
    </g>
  );
};

/** v3.2 G1 SlowCameraRig (capped at 1.00 -> 1.025 gentle drift; NEVER wrap HUD Header or FormulaRail inside!) */
export const SlowCameraRig: React.FC<{
  frame: number;
  shotStartSec: number;
  shotDurSec: number;
  direction?: "in" | "out";
  maxScaleDelta?: number;
  children: React.ReactNode;
}> = ({ frame, shotStartSec, shotDurSec, direction = "in", maxScaleDelta = 0.025, children }) => {
  const p = clamp01((frame / 60 - shotStartSec) / Math.max(1, shotDurSec));
  const sc = direction === "in" ? 1.0 + maxScaleDelta * p : 1.0 + maxScaleDelta * (1 - p);
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        transform: `scale(${sc.toFixed(4)})`,
        transformOrigin: "center center",
      }}
    >
      {children}
    </div>
  );
};

/** Helper: point along a rectangle perimeter (clockwise from top-left) for live pen-tip dot */
function rectPerimeterPoint(x: number, y: number, w: number, h: number, p: number): [number, number] {
  const perim = 2 * (w + h);
  let d = clamp01(p) * perim;
  if (d <= w) return [x + d, y];
  d -= w;
  if (d <= h) return [x + w, y + d];
  d -= h;
  if (d <= w) return [x + w - d, y + h];
  d -= w;
  return [x, y + h - d];
}

/** v3.3 Pen-Drawn Apple Editorial Card with 3-tier Drawing Tempo (fast 340ms / normal 540ms / hero 880ms; zero left stripe) */
export const EditorialCard: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  rx?: number;
  fill?: string;
  accent?: string;
  pace?: DrawPace;
  frame: number;
  startSec: number;
  durMs?: number;
}> = ({ x, y, w, h, rx = 18, fill = "#fffdf8", accent, pace = "normal", frame, startSec, durMs }) => {
  const traceDur =
    durMs !== undefined && pace === "normal"
      ? Math.max(460, durMs)
      : pace === "fast"
      ? 340
      : pace === "hero"
      ? 880
      : 540;
  const drawP = enterRange(frame, f(startSec), ms(traceDur));
  const fillP = enterRange(frame, f(startSec) + ms(Math.round(traceDur * 0.45)), ms(pace === "fast" ? 220 : 340));
  if (drawP <= 0.005) return null;

  const isDrawing = drawP < 0.985;
  const activeColor = accent || BRASS_DARK;
  const [tipX, tipY] = rectPerimeterPoint(x, y, w, h, drawP);
  const tipOp = drawP < 0.06 ? drawP / 0.06 : drawP > 0.9 ? (1 - drawP) / 0.1 : 1;
  const showNib = pace !== "fast" && isDrawing && tipOp > 0.02;

  return (
    <g>
      <rect x={x} y={y + 8} width={w} height={h} rx={rx} fill="#1f1d1a" fillOpacity={(0.055 * fillP).toFixed(3)} />
      <rect x={x} y={y} width={w} height={h} rx={rx} fill={fill} fillOpacity={fillP.toFixed(3)} />
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx={rx}
        fill="none"
        stroke="rgba(133,96,32,0.24)"
        strokeWidth={1.35}
        strokeLinecap="round"
        pathLength={1000}
        strokeDasharray="1000"
        strokeDashoffset={lerp(1000, 0, drawP)}
      />
      {isDrawing && (
        <rect
          x={x}
          y={y}
          width={w}
          height={h}
          rx={rx}
          fill="none"
          stroke={activeColor}
          strokeOpacity={((pace === "hero" ? 0.85 : 0.65) * (1 - fillP * 0.85)).toFixed(3)}
          strokeWidth={pace === "hero" ? 2.4 : 1.9}
          strokeLinecap="round"
          pathLength={1000}
          strokeDasharray="1000"
          strokeDashoffset={lerp(1000, 0, drawP)}
        />
      )}
      {showNib && (
        <g opacity={tipOp.toFixed(3)}>
          <circle cx={tipX} cy={tipY} r={pace === "hero" ? 8 : 6} fill={activeColor} fillOpacity={0.22} />
          <circle cx={tipX} cy={tipY} r={pace === "hero" ? 3.6 : 2.8} fill={activeColor} />
        </g>
      )}
    </g>
  );
};
```
