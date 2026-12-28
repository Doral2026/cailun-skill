import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, SceneTag, StudioBackground, easeInOutCubic} from '../theme';

const VIDEOS = [
  {title: '01_系统架构精讲.mp4', dur: '3h 42m', size: '4.2 GB'},
  {title: '02_大模型底层原理.mp4', dur: '5h 10m', size: '6.8 GB'},
  {title: '03_线下闭门复盘录屏.mp4', dur: '2h 18m', size: '3.1 GB'},
  {title: '04_考研高数真题冲刺.mp4', dur: '4h 05m', size: '5.4 GB'},
];

export const Scene01Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Beat 1 (0..165f): unread videos pile up in disk folder
  // Beat 2 (165..330f): videos push into Cloud AI -> Token bar plunges 100% -> 3% red alert
  const pushProgress = easeInOutCubic(
    interpolate(frame, [162, 232], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );

  // Token bar frame draws in at 168..188, liquid plunges at 190..268
  const meterAppear = spring({
    frame: Math.max(0, frame - 165),
    fps,
    config: {damping: 18, stiffness: 140},
  });

  const drainRaw = interpolate(frame, [192, 270], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // Fast accelerate then abrupt bottom-out
  const drainCurve = 1 - Math.pow(1 - drainRaw, 2.6);
  const tokenPct = Math.round(100 - drainCurve * 97); // 100% -> 3%
  const isDanger = tokenPct <= 25;

  // Alert badge pops 3 frames after bottom-out (~273f)
  const alertPop = spring({
    frame: Math.max(0, frame - 273),
    fps,
    config: {damping: 12, stiffness: 220},
  });

  const titleOpacity = interpolate(frame, [0, 14], [0, 1], {extrapolateRight: 'clamp'});
  const titleY = interpolate(frame, [0, 16], [24, 0], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      <StudioBackground showTextWall wallWords={['CAILUN', 'TOKEN', 'VIDEO', 'DORAL']} wallOpacity={0.075} />

      {/* Top breathing zone (0..26%) */}
      <div
        style={{
          position: 'absolute',
          top: 130,
          left: 76,
          right: 76,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 24,
          opacity: titleOpacity,
          transform: `translateY(${titleY}px)`,
        }}
      >
        <SceneTag step="01" label="痛点直击" />
        <div
          style={{
            fontSize: 64,
            fontWeight: 800,
            color: COLORS.white,
            textAlign: 'center',
            lineHeight: 1.22,
            letterSpacing: 1,
          }}
        >
          几十小时视频课吃灰
          <br />
          <span style={{color: COLORS.khaki}}>直接喂 AI 直接烧干额度</span>
        </div>
      </div>

      {/* Middle Zone (26%..68%): Stacked unread course videos */}
      <div
        style={{
          position: 'absolute',
          top: 470,
          left: 72,
          right: 72,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        {/* Folder header */}
        <div
          style={{
            width: '100%',
            background: COLORS.panelGlass,
            border: `1.5px solid ${COLORS.panelBorder}`,
            borderRadius: 28,
            padding: '28px 30px 32px',
            boxShadow: '0 24px 64px rgba(2, 22, 40, 0.5)',
            transform: `translateY(${-pushProgress * 28}px) scale(${1 - pushProgress * 0.04})`,
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: 22,
              paddingBottom: 18,
              borderBottom: '1px solid rgba(220,203,186,0.18)',
            }}
          >
            <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
              <div
                style={{
                  width: 18,
                  height: 18,
                  borderRadius: 5,
                  background: COLORS.khaki,
                }}
              />
              <span style={{color: COLORS.khaki, fontSize: 30, fontWeight: 700}}>
                硬盘 / 待看课程视频夹
              </span>
            </div>
            <span
              style={{
                fontFamily: MONO_FONT,
                fontSize: 24,
                color: COLORS.whiteDim,
              }}
            >
              合计 15h+ · 0% 已看
            </span>
          </div>

          <div style={{display: 'flex', flexDirection: 'column', gap: 16}}>
            {VIDEOS.map((v, idx) => {
              const cardIn = spring({
                frame: Math.max(0, frame - (12 + idx * 6)),
                fps,
                config: {damping: 16, stiffness: 150},
              });
              const slideOut = interpolate(
                pushProgress,
                [idx * 0.14, idx * 0.14 + 0.55],
                [0, 1],
                {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
              );
              return (
                <div
                  key={v.title}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '20px 24px',
                    borderRadius: 18,
                    background: 'rgba(15, 72, 114, 0.42)',
                    border: `1px solid ${slideOut > 0.3 ? 'rgba(224,108,98,0.55)' : 'rgba(220,203,186,0.22)'}`,
                    opacity: cardIn * (1 - slideOut * 0.25),
                    transform: `translateY(${(1 - cardIn) * 32 + slideOut * 14}px)`,
                  }}
                >
                  <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
                    {/* Unread coral dot */}
                    <div
                      style={{
                        width: 14,
                        height: 14,
                        borderRadius: '50%',
                        background: COLORS.coral,
                        boxShadow: `0 0 12px ${COLORS.coral}`,
                      }}
                    />
                    <span style={{color: COLORS.white, fontSize: 28, fontWeight: 600}}>
                      {v.title}
                    </span>
                  </div>
                  <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                    <span
                      style={{
                        fontFamily: MONO_FONT,
                        fontSize: 24,
                        color: COLORS.khaki,
                        background: 'rgba(2, 22, 40, 0.5)',
                        padding: '5px 14px',
                        borderRadius: 10,
                      }}
                    >
                      {v.dur}
                    </span>
                    <span style={{fontSize: 22, color: COLORS.coral, fontWeight: 700}}>未打开</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Downward arrow to Cloud AI */}
        <div
          style={{
            marginTop: 20,
            marginBottom: 16,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            opacity: meterAppear,
            transform: `scale(${0.85 + meterAppear * 0.15})`,
          }}
        >
          <div
            style={{
              padding: '8px 24px',
              borderRadius: 999,
              background: COLORS.coralSoft,
              border: `1.5px solid ${COLORS.coral}`,
              color: '#FFD2CE',
              fontSize: 25,
              fontWeight: 700,
              letterSpacing: 1,
            }}
          >
            ↓ 直接整段视频丢给云端 AI 总结
          </div>
        </div>

        {/* Bottom Zone (above subtitle safe area): Wide Token Quota Bar */}
        <div
          style={{
            width: '100%',
            background: COLORS.panelGlass,
            border: `2px solid ${isDanger ? COLORS.coral : COLORS.khakiLine}`,
            borderRadius: 28,
            padding: '28px 34px 32px',
            opacity: meterAppear,
            transform: `translateY(${(1 - meterAppear) * 40}px)`,
            boxShadow: isDanger
              ? '0 18px 54px rgba(224, 108, 98, 0.34)'
              : '0 18px 48px rgba(2, 22, 40, 0.45)',
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'baseline',
              marginBottom: 18,
            }}
          >
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <span style={{color: COLORS.white, fontSize: 32, fontWeight: 700}}>
                云端 AI Token 剩余额度
              </span>
              <span style={{fontSize: 22, color: COLORS.whiteDim}}>（示意）</span>
            </div>
            <span
              style={{
                fontFamily: MONO_FONT,
                fontSize: 52,
                fontWeight: 900,
                color: isDanger ? COLORS.coral : COLORS.khaki,
              }}
            >
              {tokenPct}%
            </span>
          </div>

          {/* Horizontal liquid bar */}
          <div
            style={{
              width: '100%',
              height: 44,
              borderRadius: 22,
              background: 'rgba(2, 22, 40, 0.85)',
              border: '1.5px solid rgba(255,255,255,0.16)',
              overflow: 'hidden',
              padding: 4,
            }}
          >
            <div
              style={{
                width: `${Math.max(3, tokenPct)}%`,
                height: '100%',
                borderRadius: 18,
                background: isDanger
                  ? `linear-gradient(90deg, #C8453B 0%, ${COLORS.coral} 100%)`
                  : `linear-gradient(90deg, ${COLORS.skyLine} 0%, ${COLORS.khaki} 100%)`,
                boxShadow: isDanger ? `0 0 24px ${COLORS.coral}` : undefined,
              }}
            />
          </div>

          {/* Delayed 3-frame red alert pop */}
          <div
            style={{
              marginTop: 20,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              opacity: alertPop,
              transform: `scale(${0.86 + alertPop * 0.14})`,
            }}
          >
            <span style={{color: '#FFD2CE', fontSize: 26, fontWeight: 700}}>
              ⚠ 仅上传 2 个长视频，月度额度直接见底
            </span>
            <span
              style={{
                background: COLORS.coral,
                color: COLORS.white,
                fontSize: 22,
                fontWeight: 800,
                padding: '6px 16px',
                borderRadius: 10,
              }}
            >
              额度告警
            </span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
