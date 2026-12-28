import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, SceneTag, StudioBackground, easeInOutCubic} from '../theme';

const HEAVY_TASKS = [
  {num: '01', name: '语音转写', sub: '长音频转逐字稿'},
  {num: '02', name: '自动抽帧', sub: '全视频提取画面'},
  {num: '03', name: '砍重复帧', sub: '剔除静态冗余图'},
  {num: '04', name: '对齐时间轴', sub: '图文按时码缝合'},
];

export const Scene02Split: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Beat 1 (0..210f): Cloud LLM eats filmstrip + long audio waveform -> Token meter shoots up
  // Beat 2 (210..531f): Khaki divider draws left->right, 4 heavy tasks drop into Local 0 Token box
  const dividerProgress = easeInOutCubic(
    interpolate(frame, [205, 228], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );

  // Each task detaches at 235 + i*24
  const landedCount = HEAVY_TASKS.reduce((acc, _, i) => {
    return acc + (frame >= 245 + i * 26 ? 1 : 0);
  }, 0);

  const cloudLoadPct = Math.max(8, 96 - landedCount * 22);
  const tokenBurn =
    frame < 210
      ? Math.round(interpolate(frame, [10, 205], [4200, 188400], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}))
      : Math.round(interpolate(landedCount, [0, 4], [188400, 11200]));

  const filmOffset = (frame * 5) % 120;

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      <StudioBackground />

      {/* Top header */}
      <div
        style={{
          position: 'absolute',
          top: 112,
          left: 72,
          right: 72,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 18,
        }}
      >
        <SceneTag step="02" label="底层原理拆解" />
        <div style={{fontSize: 56, fontWeight: 800, color: COLORS.white, textAlign: 'center'}}>
          为什么直接传视频最烧钱？
        </div>
      </div>

      {/* Upper Split Pane: Cloud LLM */}
      <div
        style={{
          position: 'absolute',
          top: 330,
          left: 68,
          right: 68,
          background: COLORS.panelGlass,
          border: `2px solid ${landedCount >= 4 ? COLORS.khakiLine : COLORS.coral}`,
          borderRadius: 28,
          padding: '28px 32px',
          boxShadow: '0 20px 56px rgba(2, 22, 40, 0.5)',
        }}
      >
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
            <span
              style={{
                padding: '6px 16px',
                borderRadius: 10,
                background: landedCount >= 4 ? COLORS.sageSoft : COLORS.coralSoft,
                color: landedCount >= 4 ? COLORS.sage : '#FFD2CE',
                fontSize: 24,
                fontWeight: 800,
              }}
            >
              云端大模型
            </span>
            <span style={{color: COLORS.whiteSoft, fontSize: 26, fontWeight: 600}}>
              {landedCount >= 4 ? '仅处理极少量精炼内容' : '逐帧看画面 + 听长音频'}
            </span>
          </div>
          <div style={{textAlign: 'right'}}>
            <div style={{fontFamily: MONO_FONT, fontSize: 34, fontWeight: 900, color: landedCount >= 4 ? COLORS.sage : COLORS.coral}}>
              {tokenBurn.toLocaleString()} Tokens
            </div>
            <div style={{fontSize: 20, color: COLORS.whiteDim}}>单课估算消耗（示意）</div>
          </div>
        </div>

        {/* Continuous video filmstrip */}
        <div
          style={{
            height: 92,
            borderRadius: 16,
            background: 'rgba(2, 22, 40, 0.72)',
            border: '1px solid rgba(255,255,255,0.12)',
            overflow: 'hidden',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            padding: '0 14px',
            marginBottom: 16,
            opacity: landedCount >= 4 ? 0.25 : 1,
          }}
        >
          {Array.from({length: 10}).map((_, i) => (
            <div
              key={i}
              style={{
                width: 96,
                height: 62,
                flexShrink: 0,
                borderRadius: 10,
                background: 'linear-gradient(135deg, rgba(104,174,214,0.28), rgba(220,203,186,0.18))',
                border: '1px solid rgba(220,203,186,0.35)',
                transform: `translateX(${-filmOffset}px)`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: MONO_FONT,
                fontSize: 18,
                color: COLORS.khaki,
              }}
            >
              F{String(i + 1).padStart(2, '0')}
            </div>
          ))}
        </div>

        {/* Long audio waveform */}
        <div
          style={{
            height: 64,
            borderRadius: 14,
            background: 'rgba(2, 22, 40, 0.65)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 18px',
            marginBottom: 18,
            opacity: landedCount >= 4 ? 0.25 : 1,
          }}
        >
          {Array.from({length: 36}).map((_, i) => {
            const h = 12 + Math.abs(Math.sin(i * 0.55 + frame * 0.14)) * 36;
            return (
              <div
                key={i}
                style={{
                  width: 8,
                  height: h,
                  borderRadius: 4,
                  background: i % 3 === 0 ? COLORS.coral : COLORS.skyLine,
                  opacity: 0.85,
                }}
              />
            );
          })}
        </div>

        {/* Cloud load bar */}
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
          <span style={{fontSize: 22, color: COLORS.whiteDim, width: 130}}>云端算力负载</span>
          <div
            style={{
              flex: 1,
              height: 18,
              borderRadius: 9,
              background: 'rgba(2, 22, 40, 0.9)',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                width: `${cloudLoadPct}%`,
                height: '100%',
                borderRadius: 9,
                background: landedCount >= 4 ? COLORS.sage : COLORS.coral,
                transition: 'width 0.3s ease',
              }}
            />
          </div>
          <span
            style={{
              fontFamily: MONO_FONT,
              fontSize: 24,
              fontWeight: 800,
              color: landedCount >= 4 ? COLORS.sage : COLORS.coral,
              width: 70,
              textAlign: 'right',
            }}
          >
            {cloudLoadPct}%
          </span>
        </div>
      </div>

      {/* Warm Khaki Split Divider (draws left -> right) */}
      <div
        style={{
          position: 'absolute',
          top: 750,
          left: 68,
          right: 68,
          display: 'flex',
          alignItems: 'center',
          gap: 18,
        }}
      >
        <div
          style={{
            height: 3,
            flex: 1,
            background: COLORS.khaki,
            transformOrigin: 'left center',
            transform: `scaleX(${dividerProgress})`,
          }}
        />
        <div
          style={{
            opacity: dividerProgress,
            color: COLORS.khaki,
            fontSize: 26,
            fontWeight: 800,
            letterSpacing: 2,
            padding: '6px 20px',
            borderRadius: 999,
            background: 'rgba(2, 22, 40, 0.72)',
            border: `1.5px solid ${COLORS.khaki}`,
          }}
        >
          重活剥离下沉到本地
        </div>
        <div
          style={{
            height: 3,
            flex: 1,
            background: COLORS.khaki,
            transformOrigin: 'right center',
            transform: `scaleX(${dividerProgress})`,
          }}
        />
      </div>

      {/* Lower Split Pane: Local Machine (0 Token) */}
      <div
        style={{
          position: 'absolute',
          top: 830,
          left: 68,
          right: 68,
          background: 'rgba(4, 30, 52, 0.78)',
          border: `2px solid ${COLORS.sage}`,
          borderRadius: 28,
          padding: '30px 32px 34px',
          opacity: interpolate(frame, [195, 220], [0.25, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
          boxShadow: '0 24px 64px rgba(2, 22, 40, 0.55)',
        }}
      >
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 26}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
            <span
              style={{
                padding: '6px 16px',
                borderRadius: 10,
                background: COLORS.sageSoft,
                color: COLORS.sage,
                fontSize: 26,
                fontWeight: 800,
              }}
            >
              自己电脑本地挂跑
            </span>
            <span style={{color: COLORS.whiteSoft, fontSize: 25}}>不花大模型一分钱</span>
          </div>
          <span
            style={{
              fontFamily: MONO_FONT,
              fontSize: 38,
              fontWeight: 900,
              color: COLORS.sage,
            }}
          >
            0 Token
          </span>
        </div>

        {/* 2x2 Grid of 4 Heavy Tasks dropping down */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: 20,
          }}
        >
          {HEAVY_TASKS.map((t, i) => {
            const drop = spring({
              frame: Math.max(0, frame - (232 + i * 26)),
              fps,
              config: {damping: 15, stiffness: 130},
            });
            return (
              <div
                key={t.num}
                style={{
                  padding: '26px 24px',
                  borderRadius: 20,
                  background: 'rgba(15, 72, 114, 0.52)',
                  border: `1.5px solid ${drop > 0.5 ? COLORS.khaki : 'rgba(255,255,255,0.1)'}`,
                  opacity: drop,
                  transform: `translateY(${(1 - drop) * -120}px) scale(${0.92 + drop * 0.08})`,
                }}
              >
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10}}>
                  <span style={{fontFamily: MONO_FONT, fontSize: 22, color: COLORS.khaki, fontWeight: 800}}>
                    LOCAL {t.num}
                  </span>
                  <span style={{fontSize: 20, color: COLORS.sage, fontWeight: 700}}>● 本地运行</span>
                </div>
                <div style={{fontSize: 34, fontWeight: 800, color: COLORS.white, marginBottom: 6}}>
                  {t.name}
                </div>
                <div style={{fontSize: 23, color: COLORS.whiteSoft}}>{t.sub}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
