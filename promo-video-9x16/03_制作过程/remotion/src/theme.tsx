import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';

export const COLORS = {
  bgDeep: '#021628',
  bgMain: '#0F4872',
  bgGlow: '#2A6D9B',
  bgFloor: '#20567E',
  skyLine: '#68AED6',
  khaki: '#DCCBBA',
  khakiSoft: 'rgba(220, 203, 186, 0.16)',
  khakiLine: 'rgba(220, 203, 186, 0.36)',
  cream: '#F8F3ED',
  inkDark: '#0C2236',
  inkMuted: '#4A657A',
  white: '#FFFFFF',
  whiteSoft: 'rgba(255, 255, 255, 0.78)',
  whiteDim: 'rgba(255, 255, 255, 0.45)',
  coral: '#E06C62',
  coralSoft: 'rgba(224, 108, 98, 0.18)',
  sage: '#7CC69E',
  sageSoft: 'rgba(124, 198, 158, 0.18)',
  panelGlass: 'rgba(6, 28, 48, 0.62)',
  panelBorder: 'rgba(220, 203, 186, 0.28)',
};

export const FONT_FAMILY =
  '"PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif';

export const MONO_FONT =
  '"SF Mono", "JetBrains Mono", Menlo, Monaco, Consolas, monospace';

export const easeOutCubic = (t: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 3);
export const easeInOutCubic = (t: number) => {
  const x = Math.max(0, Math.min(1, t));
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};

export const StudioBackground: React.FC<{
  showTextWall?: boolean;
  wallWords?: string[];
  wallOpacity?: number;
}> = ({
  showTextWall = false,
  wallWords = ['CAILUN', 'DORAL', '0 TOKEN', 'SKILL'],
  wallOpacity = 0.085,
}) => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 92% 58% at 50% 22%, ${COLORS.bgGlow} 0%, ${COLORS.bgMain} 42%, ${COLORS.bgDeep} 100%)`,
        overflow: 'hidden',
      }}
    >
      {/* Subtle floor reflection */}
      <div
        style={{
          position: 'absolute',
          left: -120,
          right: -120,
          bottom: -140,
          height: 520,
          background: `radial-gradient(ellipse 70% 55% at 50% 35%, rgba(32, 86, 126, 0.55) 0%, rgba(2, 22, 40, 0) 72%)`,
          pointerEvents: 'none',
        }}
      />

      {/* Subtle architectural grid lines */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(rgba(104,174,214,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(104,174,214,0.04) 1px, transparent 1px)',
          backgroundSize: '72px 72px',
          opacity: 0.65,
          pointerEvents: 'none',
        }}
      />

      {/* Optional mf-doral-perspective-text-wall inspired kinetic wall */}
      {showTextWall && (
        <div
          style={{
            position: 'absolute',
            inset: -160,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            gap: 24,
            transform: 'perspective(900px) rotateX(14deg) rotateZ(-6deg)',
            opacity: wallOpacity,
            pointerEvents: 'none',
          }}
        >
          {Array.from({length: 11}).map((_, rowIdx) => {
            const dir = rowIdx % 2 === 0 ? 1 : -1;
            const speed = 1.1 + (rowIdx % 3) * 0.35;
            const shift = ((frame * speed * dir) % 520) - 260;
            const isOutline = rowIdx % 2 === 1;
            const word = wallWords[rowIdx % wallWords.length];
            const repeated = `${word}  ·  ${word}  ·  ${word}  ·  ${word}  ·  ${word}`;
            return (
              <div
                key={rowIdx}
                style={{
                  whiteSpace: 'nowrap',
                  fontFamily: FONT_FAMILY,
                  fontWeight: 900,
                  fontSize: 128,
                  letterSpacing: 12,
                  lineHeight: 1.0,
                  transform: `translateX(${shift}px)`,
                  color: isOutline ? 'transparent' : COLORS.khaki,
                  WebkitTextStroke: isOutline ? `2px ${COLORS.skyLine}` : undefined,
                }}
              >
                {repeated}
              </div>
            );
          })}
        </div>
      )}

      {/* Vignette */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(circle at 50% 44%, transparent 52%, rgba(2, 22, 40, 0.62) 100%)',
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};

export const SceneTag: React.FC<{label: string; step?: string; opacity?: number}> = ({
  label,
  step,
  opacity = 1,
}) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 12,
      padding: '10px 24px',
      borderRadius: 999,
      background: 'rgba(2, 22, 40, 0.56)',
      border: `1.5px solid ${COLORS.khakiLine}`,
      color: COLORS.khaki,
      fontSize: 26,
      fontWeight: 700,
      letterSpacing: 2,
      opacity,
      boxShadow: '0 8px 24px rgba(2, 22, 40, 0.32)',
    }}
  >
    {step && (
      <span
        style={{
          fontFamily: MONO_FONT,
          fontSize: 22,
          color: COLORS.inkDark,
          background: COLORS.khaki,
          padding: '2px 10px',
          borderRadius: 999,
          fontWeight: 800,
        }}
      >
        {step}
      </span>
    )}
    <span>{label}</span>
  </div>
);

export const fadeInOut = (frame: number, total: number, fadeIn = 10, fadeOut = 10) => {
  const i = interpolate(frame, [0, fadeIn], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const o = interpolate(frame, [total - fadeOut, total], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return Math.min(i, o);
};
