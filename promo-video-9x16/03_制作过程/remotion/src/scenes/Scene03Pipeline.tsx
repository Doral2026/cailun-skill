import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, SceneTag, StudioBackground, easeInOutCubic} from '../theme';

type FrameKind = 'dup' | 'occluded' | 'keep';

const FRAMES: {id: string; kind: FrameKind; label: string; detail: string}[] = [
  {id: '00:02', kind: 'keep', label: '板书变化 #1', detail: '核心定理推导'},
  {id: '00:05', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:08', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:11', kind: 'occluded', label: '走动遮挡', detail: '老师挡住黑板'},
  {id: '00:14', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:17', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:20', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:23', kind: 'keep', label: 'PPT 翻页 #2', detail: '架构总览图'},
  {id: '00:26', kind: 'dup', label: '静态重复', detail: '同上画面'},
  {id: '00:29', kind: 'dup', label: '静态重复', detail: '同上画面'},
];

export const Scene03Pipeline: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Total 711 frames (28.7s..52.4s)
  // 0..170f: Title + Folder + Dual audio track (faster-whisper / 0.1s .srt)
  // 170..560f: 5x2 Frame matrix + dhash vertical scan + T09k-FileFilter drops 8 junk frames, keeps 2
  // 560..711f: 2 kept frames converge to bottom AI OCR & Summary node

  const trackIn = spring({frame: Math.max(0, frame - 90), fps, config: {damping: 16, stiffness: 140}});
  const srtCheck = spring({frame: Math.max(0, frame - 260), fps, config: {damping: 12, stiffness: 200}});
  const matrixIn = spring({frame: Math.max(0, frame - 350), fps, config: {damping: 16, stiffness: 140}});

  // Scan sweeps from top row to bottom row across frames 395..485
  const scanProg = easeInOutCubic(
    interpolate(frame, [395, 485], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );
  // Drop junk frames after scan passes (~475..555)
  const dropProg = easeInOutCubic(
    interpolate(frame, [475, 545], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );
  // Connect to AI node (555..635)
  const aiIn = spring({frame: Math.max(0, frame - 560), fps, config: {damping: 16, stiffness: 140}});

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      <StudioBackground />

      {/* Top Title (doral-semantic-kinetic-grammar step header) */}
      <div
        style={{
          position: 'absolute',
          top: 100,
          left: 68,
          right: 68,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 14,
        }}
      >
        <SceneTag step="03" label="蔡伦.skill 本地流水线" />
        <div style={{fontSize: 54, fontWeight: 800, color: COLORS.white, textAlign: 'center'}}>
          先在本地砍掉 <span style={{color: COLORS.khaki}}>90% 废画面</span>
        </div>
      </div>

      {/* Stage 1: Folder -> Dual Audio Track */}
      <div
        style={{
          position: 'absolute',
          top: 295,
          left: 64,
          right: 64,
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 18,
          opacity: trackIn,
          transform: `translateY(${(1 - trackIn) * 28}px)`,
        }}
      >
        <div
          style={{
            background: COLORS.panelGlass,
            border: `1.5px solid ${COLORS.khakiLine}`,
            borderRadius: 22,
            padding: '22px 24px',
          }}
        >
          <div style={{fontFamily: MONO_FONT, fontSize: 20, color: COLORS.khaki, marginBottom: 6}}>
            STEP 1A · 本地 ASR
          </div>
          <div style={{fontSize: 29, fontWeight: 800, color: COLORS.white, marginBottom: 4}}>
            高精度模型转逐字稿
          </div>
          <div style={{fontSize: 21, color: COLORS.whiteSoft}}>faster-whisper 本地离线跑</div>
        </div>

        <div
          style={{
            background: COLORS.panelGlass,
            border: `1.5px solid ${srtCheck > 0.3 ? COLORS.sage : COLORS.khakiLine}`,
            borderRadius: 22,
            padding: '22px 24px',
          }}
        >
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6}}>
            <span style={{fontFamily: MONO_FONT, fontSize: 20, color: COLORS.sage}}>STEP 1B · 秒导字幕</span>
            <span style={{fontSize: 22, color: COLORS.sage, fontWeight: 800, opacity: srtCheck}}>✓ 0.1s</span>
          </div>
          <div style={{fontSize: 29, fontWeight: 800, color: COLORS.white, marginBottom: 4}}>
            现成 .srt / .vtt 秒导
          </div>
          <div style={{fontSize: 21, color: COLORS.whiteSoft}}>跳过转写直接进入抽帧</div>
        </div>
      </div>

      {/* Stage 2: 5x2 Frame Filter Matrix (T09k-FileFilter inspired) */}
      <div
        style={{
          position: 'absolute',
          top: 495,
          left: 64,
          right: 64,
          background: COLORS.panelGlass,
          border: `1.5px solid ${COLORS.panelBorder}`,
          borderRadius: 28,
          padding: '26px 26px 30px',
          opacity: matrixIn,
          transform: `translateY(${(1 - matrixIn) * 32}px)`,
          overflow: 'hidden',
        }}
      >
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <span style={{fontFamily: MONO_FONT, fontSize: 22, color: COLORS.khaki, fontWeight: 800}}>
              STEP 2 · dhash 帧过滤
            </span>
            <span style={{fontSize: 23, color: COLORS.whiteSoft}}>10 帧样本实测</span>
          </div>
          <div
            style={{
              padding: '6px 16px',
              borderRadius: 999,
              background: dropProg > 0.2 ? COLORS.coralSoft : 'rgba(220,203,186,0.14)',
              border: `1px solid ${dropProg > 0.2 ? COLORS.coral : COLORS.khakiLine}`,
              color: dropProg > 0.2 ? '#FFD2CE' : COLORS.khaki,
              fontSize: 22,
              fontWeight: 800,
            }}
          >
            {dropProg > 0.2 ? '已拦截 8 张废帧（砍掉 ~90%）' : '扫描静态重复与走动遮挡...'}
          </div>
        </div>

        {/* 2 columns x 5 rows OR 5 columns? Wait: in 952px width, 2 columns x 5 rows gives 440px wide per card!
            Wait: 5x2 grid = 5 rows x 2 cols is HUGE & super readable in 9:16 vertical! Let's use 2 cols x 5 rows! */}
        <div style={{position: 'relative', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14}}>
          {FRAMES.map((f, idx) => {
            const isKeep = f.kind === 'keep';
            const row = Math.floor(idx / 2);
            const rowThresh = row / 5;
            const scanned = scanProg >= rowThresh + 0.08;
            const slideOut = !isKeep ? dropProg : 0;

            return (
              <div
                key={f.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '16px 20px',
                  borderRadius: 16,
                  background: isKeep && scanned
                    ? 'rgba(124, 198, 158, 0.22)'
                    : f.kind === 'occluded' && scanned
                    ? 'rgba(224, 108, 98, 0.18)'
                    : 'rgba(15, 72, 114, 0.45)',
                  border: `1.5px solid ${
                    isKeep && scanned
                      ? COLORS.sage
                      : scanned && !isKeep
                      ? 'rgba(224, 108, 98, 0.55)'
                      : 'rgba(220,203,186,0.2)'
                  }`,
                  opacity: isKeep ? 1 : 1 - slideOut * 0.78,
                  transform: isKeep
                    ? `scale(${1 + dropProg * 0.04})`
                    : `translateX(${slideOut * 75}px) scale(${1 - slideOut * 0.08})`,
                }}
              >
                <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                  <span
                    style={{
                      fontFamily: MONO_FONT,
                      fontSize: 20,
                      color: isKeep ? COLORS.sage : COLORS.whiteDim,
                      fontWeight: 700,
                    }}
                  >
                    {f.id}
                  </span>
                  <div>
                    <div
                      style={{
                        fontSize: 24,
                        fontWeight: 800,
                        color: isKeep ? COLORS.white : COLORS.whiteSoft,
                        textDecoration: !isKeep && scanned ? 'line-through' : 'none',
                      }}
                    >
                      {f.label}
                    </div>
                    <div style={{fontSize: 19, color: COLORS.whiteDim}}>{f.detail}</div>
                  </div>
                </div>
                <span
                  style={{
                    fontSize: 22,
                    fontWeight: 900,
                    color: isKeep ? COLORS.sage : COLORS.coral,
                    opacity: scanned ? 1 : 0.2,
                  }}
                >
                  {isKeep ? '✓ 保留' : '✕ 砍掉'}
                </span>
              </div>
            );
          })}

          {/* Vertical scanning Khaki beam */}
          {scanProg > 0.01 && scanProg < 0.99 && (
            <div
              style={{
                position: 'absolute',
                left: -10,
                right: -10,
                top: `${scanProg * 100}%`,
                height: 6,
                background: `linear-gradient(90deg, transparent, ${COLORS.khaki}, transparent)`,
                boxShadow: `0 0 24px ${COLORS.khaki}`,
                pointerEvents: 'none',
              }}
            />
          )}
        </div>
      </div>

      {/* Stage 3: Final AI OCR & Summary Node (only 2 frames enter) */}
      <div
        style={{
          position: 'absolute',
          top: 1255,
          left: 64,
          right: 64,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: aiIn,
          transform: `translateY(${(1 - aiIn) * 34}px)`,
        }}
      >
        {/* Connector */}
        <div
          style={{
            width: 3,
            height: 44,
            background: COLORS.khaki,
            marginBottom: 12,
          }}
        />
        <div
          style={{
            width: '100%',
            background: 'linear-gradient(135deg, rgba(220,203,186,0.18), rgba(15,72,114,0.68))',
            border: `2px solid ${COLORS.khaki}`,
            borderRadius: 26,
            padding: '26px 32px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            boxShadow: '0 20px 52px rgba(2, 22, 40, 0.5)',
          }}
        >
          <div>
            <div style={{fontFamily: MONO_FONT, fontSize: 21, color: COLORS.khaki, fontWeight: 800, marginBottom: 6}}>
              STEP 3 · 仅传极少量变化帧给 AI
            </div>
            <div style={{fontSize: 34, fontWeight: 800, color: COLORS.white}}>
              AI 识字 OCR + 核心要点提炼
            </div>
          </div>
          <div
            style={{
              padding: '12px 22px',
              borderRadius: 16,
              background: COLORS.khaki,
              color: COLORS.inkDark,
              fontSize: 26,
              fontWeight: 900,
              textAlign: 'center',
            }}
          >
            只传 2 帧
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
