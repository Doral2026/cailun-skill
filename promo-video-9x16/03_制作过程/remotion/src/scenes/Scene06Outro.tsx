import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, StudioBackground, easeInOutCubic} from '../theme';

const STRIPS = ['3h 42m', '5h 10m', '2h 18m', '4h 05m', '3h 15m', '2h 50m', '4h 30m'];

export const Scene06Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Total 435 frames (89.3s..103.78s)
  // Beat 1 (0..220f): 7 vertical Khaki video strips (geometric bamboo-slip metaphor) compress inward -> Book cover "蔡伦.skill"
  // Beat 2 (220..435f): Open-source pills "已开源 · 搜索 cailun-skill" & "评论区扣「蔡伦」也发你" + Doral silent IP reaction

  const compress = easeInOutCubic(
    interpolate(frame, [40, 125], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );
  const bookReveal = spring({
    frame: Math.max(0, frame - 110),
    fps,
    config: {damping: 16, stiffness: 120},
  });
  const pill1 = spring({
    frame: Math.max(0, frame - 225),
    fps,
    config: {damping: 15, stiffness: 150},
  });
  const pill2 = spring({
    frame: Math.max(0, frame - 258),
    fps,
    config: {damping: 15, stiffness: 150},
  });
  const ipPop = spring({
    frame: Math.max(0, frame - 265),
    fps,
    config: {damping: 14, stiffness: 160},
  });

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      {/* Local mf-doral-perspective-text-wall inspired Prussian Blue kinetic wall */}
      <StudioBackground showTextWall wallWords={['CAILUN', 'DORAL', 'OPEN SOURCE', 'SKILL']} wallOpacity={0.095} />

      {/* Top poetic tagline */}
      <div
        style={{
          position: 'absolute',
          top: 130,
          left: 72,
          right: 72,
          textAlign: 'center',
        }}
      >
        <div
          style={{
            fontSize: 32,
            color: COLORS.khaki,
            fontWeight: 700,
            letterSpacing: 3,
            marginBottom: 16,
            opacity: interpolate(frame, [0, 18], [0, 1], {extrapolateRight: 'clamp'}),
          }}
        >
          古人把一车竹简压成几页纸
        </div>
        <div
          style={{
            fontSize: 56,
            color: COLORS.white,
            fontWeight: 900,
            lineHeight: 1.25,
            opacity: interpolate(frame, [20, 42], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
          }}
        >
          把几十小时视频课
          <br />
          压成<span style={{color: COLORS.khaki}}>十分钟能读完的书</span>
        </div>
      </div>

      {/* Center Stage: 7 Vertical Khaki Geometric Strips -> Compress into Minimal Book */}
      <div
        style={{
          position: 'absolute',
          top: 430,
          left: 0,
          right: 0,
          height: 540,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {/* 7 geometric strips compressing to center */}
        {compress < 0.96 && (
          <div style={{position: 'relative', width: 900, height: 420, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            {STRIPS.map((dur, idx) => {
              const offsetFromCenter = idx - 3;
              const x = offsetFromCenter * 116 * (1 - compress);
              return (
                <div
                  key={dur}
                  style={{
                    position: 'absolute',
                    width: 86,
                    height: 390,
                    borderRadius: 16,
                    background: 'linear-gradient(180deg, rgba(220,203,186,0.92), rgba(186,162,138,0.85))',
                    border: '2px solid rgba(255,255,255,0.45)',
                    transform: `translateX(${x}px) scaleX(${1 - compress * 0.45})`,
                    opacity: 1 - compress * 0.9,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '26px 0',
                    boxShadow: '0 16px 36px rgba(2, 22, 40, 0.45)',
                  }}
                >
                  <div style={{width: 28, height: 4, borderRadius: 2, background: COLORS.inkDark, opacity: 0.45}} />
                  <span
                    style={{
                      writingMode: 'vertical-rl',
                      fontFamily: MONO_FONT,
                      fontSize: 24,
                      fontWeight: 900,
                      color: COLORS.inkDark,
                      letterSpacing: 3,
                    }}
                  >
                    {dur}
                  </span>
                  <div style={{width: 28, height: 4, borderRadius: 2, background: COLORS.inkDark, opacity: 0.45}} />
                </div>
              );
            })}
          </div>
        )}

        {/* Morphed Book Cover (T21a-MethodRecap convergence) */}
        <div
          style={{
            position: 'absolute',
            width: 440,
            height: 510,
            borderRadius: '14px 32px 32px 14px',
            background: `linear-gradient(145deg, ${COLORS.cream} 0%, ${COLORS.khaki} 100%)`,
            borderLeft: '24px solid #123B59',
            boxShadow: '0 32px 84px rgba(2, 22, 40, 0.65), inset 0 0 0 2px rgba(255,255,255,0.55)',
            opacity: bookReveal,
            transform: `scale(${0.74 + bookReveal * 0.26})`,
            padding: '48px 40px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div
              style={{
                fontFamily: MONO_FONT,
                fontSize: 21,
                fontWeight: 800,
                color: '#1C547A',
                letterSpacing: 2,
                marginBottom: 14,
              }}
            >
              OPEN SOURCE SKILL
            </div>
            <div style={{fontSize: 66, fontWeight: 900, color: COLORS.inkDark, lineHeight: 1.1}}>
              蔡伦.skill
            </div>
            <div
              style={{
                marginTop: 14,
                fontFamily: MONO_FONT,
                fontSize: 28,
                fontWeight: 800,
                color: '#1C547A',
              }}
            >
              cailun-skill
            </div>
          </div>

          <div
            style={{
              borderTop: '2px solid rgba(12, 34, 54, 0.16)',
              paddingTop: 22,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <span style={{fontSize: 24, fontWeight: 800, color: COLORS.inkDark}}>本地 0 Token · 离线电子书</span>
            <span style={{fontFamily: MONO_FONT, fontSize: 22, fontWeight: 800, color: '#1C547A'}}>Doral</span>
          </div>
        </div>
      </div>

      {/* Bottom Open-Source Action Pills (No URLs) */}
      <div
        style={{
          position: 'absolute',
          top: 1030,
          left: 72,
          right: 72,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 22,
        }}
      >
        <div
          style={{
            width: '100%',
            padding: '28px 36px',
            borderRadius: 24,
            background: COLORS.panelGlass,
            border: `2px solid ${COLORS.khaki}`,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            opacity: pill1,
            transform: `translateY(${(1 - pill1) * 32}px)`,
            boxShadow: '0 18px 48px rgba(2, 22, 40, 0.45)',
          }}
        >
          <span style={{fontSize: 30, fontWeight: 800, color: COLORS.white}}>项目已开源 · 直接搜索</span>
          <span
            style={{
              fontFamily: MONO_FONT,
              fontSize: 34,
              fontWeight: 900,
              color: COLORS.inkDark,
              background: COLORS.khaki,
              padding: '8px 22px',
              borderRadius: 14,
            }}
          >
            cailun-skill
          </span>
        </div>

        <div
          style={{
            width: '100%',
            padding: '26px 36px',
            borderRadius: 24,
            background: 'rgba(124, 198, 158, 0.14)',
            border: `2px solid ${COLORS.sage}`,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            opacity: pill2,
            transform: `translateY(${(1 - pill2) * 32}px)`,
          }}
        >
          <span style={{fontSize: 30, fontWeight: 800, color: COLORS.white}}>或者评论区直接扣</span>
          <span
            style={{
              fontSize: 34,
              fontWeight: 900,
              color: COLORS.sage,
              letterSpacing: 4,
            }}
          >
            「蔡伦」
          </span>
        </div>
      </div>

      {/* Silent Doral IP Reaction (Closed-mouth smile, muted, bottom-right safe corner) */}
      {frame >= 265 && (
        <div
          style={{
            position: 'absolute',
            right: 64,
            bottom: 270,
            width: 196,
            height: 196,
            borderRadius: '50%',
            overflow: 'hidden',
            border: `4px solid ${COLORS.khaki}`,
            boxShadow: '0 18px 48px rgba(2, 22, 40, 0.65)',
            opacity: ipPop,
            transform: `scale(${0.65 + ipPop * 0.35})`,
          }}
        >
          <OffthreadVideo
            src={staticFile('doral_smile.mp4')}
            muted
            style={{width: '100%', height: '100%', objectFit: 'cover'}}
          />
        </div>
      )}
    </AbsoluteFill>
  );
};
