import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, SceneTag, StudioBackground, easeInOutCubic} from '../theme';

const EPISODES = [
  {id: '01', name: '01_系统导论与环境搭建.mp4', dur: '48 min', shortest: false},
  {id: '02', name: '02_核心概念速通.mp4', dur: '12 min', shortest: true},
  {id: '03', name: '03_架构拆解与实战.mp4', dur: '55 min', shortest: false},
  {id: '04', name: '04_典型案例复盘.mp4', dur: '41 min', shortest: false},
  {id: '05', name: '05_高频避坑清单.mp4', dur: '36 min', shortest: false},
  {id: '06', name: '06_综合答疑录屏.mp4', dur: '29 min', shortest: false},
];

export const Scene05Details: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Total 405 frames (75.8s..89.3s)
  // Act 1 (0..185f, T09f-BatchQueue): 6-episode queue -> highlights shortest (02) -> pilot done ✓ -> batch checks remaining 5
  // Act 2 (185..405f, T09v-PickerSwitch): Mode picker expands -> cursor clicks "qa 讲题模式" -> preview card switches to QA breakdown

  const actSwitch = easeInOutCubic(
    interpolate(frame, [182, 206], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );

  // Act 1 pilot progress (frames 35..85), approved at 90, batch queue checks 100..155
  const pilotProg = interpolate(frame, [35, 85], [0, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pilotDone = frame >= 88;
  const checkedOthers = Math.min(5, Math.max(0, Math.floor((frame - 98) / 11)));
  const totalQueued = (pilotDone ? 1 : 0) + checkedOthers;

  // Act 2 dropdown opens at 225..245, cursor moves to QA at 248..278, clicks at 282, closes at 292 -> QA card active
  const menuOpen =
    frame >= 225 && frame < 292
      ? spring({frame: frame - 225, fps, config: {damping: 16, stiffness: 180}})
      : 0;
  const isQaMode = frame >= 286;
  const cursorT = easeInOutCubic(
    interpolate(frame, [245, 278], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      <StudioBackground />

      {/* Top Header */}
      <div
        style={{
          position: 'absolute',
          top: 104,
          left: 68,
          right: 68,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 16,
        }}
      >
        <SceneTag step="05" label={actSwitch > 0.5 ? '双模式自由切换' : '单集试点防返工'} />
        <div style={{fontSize: 54, fontWeight: 800, color: COLORS.white, textAlign: 'center'}}>
          {actSwitch > 0.5 ? (
            <>
              课程讲义 / <span style={{color: COLORS.khaki}}>讲题逐题解析</span>
            </>
          ) : (
            <>
              超两集默认 <span style={{color: COLORS.khaki}}>先跑最短一集试点</span>
            </>
          )}
        </div>
      </div>

      {/* ACT 1: Shortest-First Pilot Queue (T09f-BatchQueue) */}
      {actSwitch < 0.98 && (
        <div
          style={{
            position: 'absolute',
            top: 325,
            left: 64,
            right: 64,
            background: COLORS.panelGlass,
            border: `2px solid ${COLORS.panelBorder}`,
            borderRadius: 28,
            padding: '30px 30px 34px',
            opacity: 1 - actSwitch,
            transform: `translateY(${-actSwitch * 50}px)`,
            boxShadow: '0 24px 64px rgba(2, 22, 40, 0.5)',
          }}
        >
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 22}}>
            <span style={{fontSize: 28, fontWeight: 800, color: COLORS.khaki}}>待处理课程队列（6 集）</span>
            <span
              style={{
                fontFamily: MONO_FONT,
                fontSize: 26,
                fontWeight: 900,
                color: pilotDone ? COLORS.sage : COLORS.whiteSoft,
                background: 'rgba(2, 22, 40, 0.65)',
                padding: '6px 18px',
                borderRadius: 12,
              }}
            >
              放行队列 {totalQueued} / 6
            </span>
          </div>

          <div style={{display: 'flex', flexDirection: 'column', gap: 14}}>
            {EPISODES.map((ep, idx) => {
              const rowIn = spring({frame: Math.max(0, frame - idx * 4), fps, config: {damping: 16, stiffness: 160}});
              const otherIdx = idx < 1 ? idx : idx - 1;
              const isChecked = ep.shortest ? pilotDone : pilotDone && otherIdx < checkedOthers;
              return (
                <div
                  key={ep.id}
                  style={{
                    padding: '20px 22px',
                    borderRadius: 18,
                    background: ep.shortest
                      ? 'rgba(220, 203, 186, 0.2)'
                      : isChecked
                      ? 'rgba(124, 198, 158, 0.14)'
                      : 'rgba(15, 72, 114, 0.44)',
                    border: `2px solid ${
                      ep.shortest ? COLORS.khaki : isChecked ? COLORS.sage : 'rgba(220,203,186,0.18)'
                    }`,
                    opacity: rowIn,
                    transform: `translateY(${ep.shortest ? -8 : 0}px)`,
                  }}
                >
                  <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                    <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                      <div
                        style={{
                          width: 30,
                          height: 30,
                          borderRadius: 8,
                          background: isChecked ? COLORS.sage : 'rgba(2,22,40,0.6)',
                          border: `2px solid ${isChecked ? COLORS.sage : COLORS.khakiLine}`,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          color: COLORS.inkDark,
                          fontWeight: 900,
                          fontSize: 20,
                        }}
                      >
                        {isChecked ? '✓' : ''}
                      </div>
                      <span style={{fontSize: 26, fontWeight: 700, color: COLORS.white}}>{ep.name}</span>
                    </div>
                    <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
                      {ep.shortest && (
                        <span
                          style={{
                            padding: '4px 12px',
                            borderRadius: 8,
                            background: COLORS.khaki,
                            color: COLORS.inkDark,
                            fontSize: 20,
                            fontWeight: 900,
                          }}
                        >
                          ★ 最短试点
                        </span>
                      )}
                      <span style={{fontFamily: MONO_FONT, fontSize: 23, color: COLORS.whiteSoft}}>{ep.dur}</span>
                    </div>
                  </div>

                  {/* Pilot mini progress bar inside shortest episode */}
                  {ep.shortest && (
                    <div style={{marginTop: 14, display: 'flex', alignItems: 'center', gap: 14}}>
                      <div
                        style={{
                          flex: 1,
                          height: 10,
                          borderRadius: 5,
                          background: 'rgba(2,22,40,0.75)',
                          overflow: 'hidden',
                        }}
                      >
                        <div
                          style={{
                            width: `${pilotProg}%`,
                            height: '100%',
                            background: pilotDone ? COLORS.sage : COLORS.khaki,
                          }}
                        />
                      </div>
                      <span style={{fontSize: 20, fontWeight: 800, color: pilotDone ? COLORS.sage : COLORS.khaki}}>
                        {pilotDone ? '✓ 样稿通过 → 放行全量' : '跑试点样稿中...'}
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ACT 2: Mode Picker Switch lecture -> qa (T09v-PickerSwitch) */}
      {actSwitch > 0.02 && (
        <div
          style={{
            position: 'absolute',
            top: 325,
            left: 64,
            right: 64,
            opacity: actSwitch,
            transform: `translateY(${(1 - actSwitch) * 50}px)`,
          }}
        >
          {/* Mode Picker Bar */}
          <div
            style={{
              background: COLORS.panelGlass,
              border: `2px solid ${COLORS.khaki}`,
              borderRadius: 24,
              padding: '24px 30px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: 22,
              position: 'relative',
              zIndex: 10,
            }}
          >
            <div>
              <div style={{fontFamily: MONO_FONT, fontSize: 20, color: COLORS.whiteDim, marginBottom: 4}}>
                OUTPUT MODE · 输出模式
              </div>
              <div style={{fontSize: 34, fontWeight: 900, color: isQaMode ? COLORS.sage : COLORS.khaki}}>
                {isQaMode ? '讲题刷题模式（qa）' : '通用课程讲义模式（lecture）'}
              </div>
            </div>
            <div
              style={{
                padding: '10px 22px',
                borderRadius: 14,
                background: 'rgba(2, 22, 40, 0.72)',
                border: `1.5px solid ${COLORS.khakiLine}`,
                color: COLORS.white,
                fontSize: 24,
                fontWeight: 700,
              }}
            >
              切换模式 ▾
            </div>

            {/* Dropdown Menu */}
            {menuOpen > 0.02 && (
              <div
                style={{
                  position: 'absolute',
                  top: 112,
                  right: 24,
                  width: 460,
                  background: '#08233B',
                  border: `2px solid ${COLORS.khaki}`,
                  borderRadius: 20,
                  padding: 12,
                  boxShadow: '0 24px 60px rgba(0,0,0,0.65)',
                  opacity: menuOpen,
                  transform: `scale(${0.92 + menuOpen * 0.08})`,
                  zIndex: 30,
                }}
              >
                <div
                  style={{
                    padding: '18px 20px',
                    borderRadius: 14,
                    color: COLORS.whiteSoft,
                    fontSize: 24,
                    fontWeight: 700,
                  }}
                >
                  📘 lecture · 线下分享 / 内部培训讲义
                </div>
                <div
                  style={{
                    padding: '18px 20px',
                    borderRadius: 14,
                    background: cursorT > 0.7 ? 'rgba(124,198,158,0.24)' : 'rgba(220,203,186,0.12)',
                    border: `1.5px solid ${cursorT > 0.7 ? COLORS.sage : COLORS.khakiLine}`,
                    color: COLORS.white,
                    fontSize: 24,
                    fontWeight: 800,
                    marginTop: 8,
                  }}
                >
                  📝 qa · 考研考证讲题 → 逐题解析
                </div>

                {/* Cursor over QA option */}
                <div
                  style={{
                    position: 'absolute',
                    left: interpolate(cursorT, [0, 1], [380, 260]),
                    top: interpolate(cursorT, [0, 1], [10, 108]),
                    pointerEvents: 'none',
                  }}
                >
                  <svg width="42" height="42" viewBox="0 0 24 24" fill="none">
                    <path d="M4 2L19 12.5L12 14L9 21L4 2Z" fill="#FFFFFF" stroke="#021628" strokeWidth="2" />
                  </svg>
                </div>
              </div>
            )}
          </div>

          {/* Live Output Preview Card */}
          <div
            style={{
              background: COLORS.cream,
              borderRadius: 28,
              padding: '32px 34px',
              border: `2.5px solid ${isQaMode ? COLORS.sage : COLORS.khaki}`,
              boxShadow: '0 24px 64px rgba(2, 22, 40, 0.5)',
            }}
          >
            {!isQaMode ? (
              <div>
                <div style={{fontSize: 22, fontWeight: 800, color: '#1C547A', marginBottom: 10}}>
                  通用课程讲义预览 · lecture
                </div>
                <div style={{fontSize: 32, fontWeight: 900, color: '#102A43', marginBottom: 18}}>
                  第 02 节：线下分享与内部培训图文讲义
                </div>
                <div style={{display: 'flex', flexDirection: 'column', gap: 14}}>
                  {['一句话速览 + 章节目录', '高清 PPT / 板书原图 + OCR 原文', '核心要点提炼 + 折叠老师逐字原话'].map((t) => (
                    <div
                      key={t}
                      style={{
                        background: '#FFFFFF',
                        border: '1px solid #D9E2EC',
                        borderRadius: 16,
                        padding: '18px 22px',
                        fontSize: 25,
                        color: '#334E68',
                        fontWeight: 600,
                      }}
                    >
                      ✓ {t}
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div>
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16}}>
                  <span style={{fontSize: 23, fontWeight: 900, color: '#1C547A'}}>
                    考研 / 考证逐题解析预览 · qa
                  </span>
                  <span
                    style={{
                      padding: '5px 14px',
                      borderRadius: 10,
                      background: '#1C547A',
                      color: '#FFFFFF',
                      fontFamily: MONO_FONT,
                      fontSize: 20,
                      fontWeight: 800,
                    }}
                  >
                    第 14 题
                  </span>
                </div>

                {[
                  {tag: '题干还原', text: '设函数 f(x) 在闭区间 [0, 1] 上连续，且满足……'},
                  {tag: '选项拆解', text: 'A. 必然存在极值点   B. 导数恒大于零   C. 有界且可积'},
                  {tag: '老师原话', text: '“看到闭区间连续先想最值定理，别一上来就盲目求导！”'},
                  {tag: '标准答案', text: '选 C · 关键突破口：直接套用闭区间连续函数可积性质'},
                ].map((block, idx) => {
                  const bIn = spring({
                    frame: Math.max(0, frame - (288 + idx * 5)),
                    fps,
                    config: {damping: 16, stiffness: 170},
                  });
                  return (
                    <div
                      key={block.tag}
                      style={{
                        background: '#FFFFFF',
                        border: `1.5px solid ${idx === 3 ? '#1C547A' : '#D9E2EC'}`,
                        borderRadius: 16,
                        padding: '16px 22px',
                        marginBottom: idx < 3 ? 14 : 0,
                        opacity: bIn,
                        transform: `translateY(${(1 - bIn) * 20}px)`,
                      }}
                    >
                      <div style={{fontSize: 20, fontWeight: 900, color: '#1C547A', marginBottom: 4}}>
                        {block.tag}
                      </div>
                      <div style={{fontSize: 24, color: '#102A43', fontWeight: idx === 3 ? 800 : 500, lineHeight: 1.45}}>
                        {block.text}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
