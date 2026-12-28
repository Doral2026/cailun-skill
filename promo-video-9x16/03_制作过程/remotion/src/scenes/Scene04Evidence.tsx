import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONT_FAMILY, MONO_FONT, SceneTag, StudioBackground, easeInOutCubic} from '../theme';

export const Scene04Evidence: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Total 702 frames (52.4s..75.8s)
  // Beat 1 (0..385f): Vertical compare (mf-shot-compare): Top "只转语音" vs Bottom "蔡伦按时间中点缝合"
  // Beat 2 (385..702f): Authentic offline HTML e-book (original #F4F7FA / #1C547A UI) + T09a-ClickPath cursor -> Lightbox zoom + 00_全课速通总览.html badge

  const stitchIn = spring({frame: Math.max(0, frame - 150), fps, config: {damping: 16, stiffness: 135}});
  const switchToHtml = easeInOutCubic(
    interpolate(frame, [382, 412], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );

  // Cursor glides to blackboard thumbnail (frames 465..495), clicks at 498, lightbox opens at 502..650
  const cursorMove = easeInOutCubic(
    interpolate(frame, [455, 492], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})
  );
  const cursorX = interpolate(cursorMove, [0, 1], [820, 560]);
  const cursorY = interpolate(cursorMove, [0, 1], [1180, 740]);
  const clickRipple = interpolate(frame, [495, 512], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const lightboxOpen = spring({frame: Math.max(0, frame - 504), fps, config: {damping: 16, stiffness: 160}});
  const overviewBadge = spring({frame: Math.max(0, frame - 600), fps, config: {damping: 14, stiffness: 180}});

  return (
    <AbsoluteFill style={{fontFamily: FONT_FAMILY}}>
      <StudioBackground />

      {/* Top Header */}
      <div
        style={{
          position: 'absolute',
          top: 98,
          left: 68,
          right: 68,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 14,
        }}
      >
        <SceneTag step="04" label={switchToHtml > 0.5 ? '真实离线 HTML 电子书' : '图文缝合对照'} />
        <div style={{fontSize: 52, fontWeight: 800, color: COLORS.white, textAlign: 'center'}}>
          {switchToHtml > 0.5 ? (
            <>
              双击浏览器即读 · <span style={{color: COLORS.khaki}}>点图放大看小字</span>
            </>
          ) : (
            <>
              语音 + 板书原图 <span style={{color: COLORS.khaki}}>按时间中点缝合</span>
            </>
          )}
        </div>
      </div>

      {/* BEAT 1: Vertical Compare (mf-shot-compare 9:16) */}
      {switchToHtml < 0.98 && (
        <div
          style={{
            position: 'absolute',
            top: 300,
            left: 64,
            right: 64,
            display: 'flex',
            flexDirection: 'column',
            gap: 26,
            opacity: 1 - switchToHtml,
            transform: `translateY(${-switchToHtml * 60}px)`,
          }}
        >
          {/* Old: Voice-only */}
          <div
            style={{
              background: COLORS.panelGlass,
              border: `2px solid ${COLORS.coral}`,
              borderRadius: 26,
              padding: '28px 32px',
            }}
          >
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18}}>
              <span
                style={{
                  padding: '6px 16px',
                  borderRadius: 10,
                  background: COLORS.coralSoft,
                  color: '#FFD2CE',
                  fontSize: 25,
                  fontWeight: 800,
                }}
              >
                以前 · 只转语音
              </span>
              <span style={{fontSize: 23, color: COLORS.coral, fontWeight: 700}}>✕ 公式与板书框架全丢</span>
            </div>
            <div style={{fontSize: 26, color: COLORS.whiteSoft, lineHeight: 1.65, marginBottom: 18}}>
              “大家看黑板左边这个式子，把这一项移过来以后，就能直接推导出下面这个核心结论……”
            </div>
            <div
              style={{
                borderRadius: 16,
                border: '2px dashed rgba(224,108,98,0.65)',
                background: 'rgba(224,108,98,0.08)',
                padding: '22px 24px',
                textAlign: 'center',
                color: '#FFD2CE',
                fontSize: 25,
                fontWeight: 700,
              }}
            >
              [ 画面缺失：看不见老师指的黑板公式与 PPT 结构 ]
            </div>
          </div>

          {/* Midpoint stitch badge */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 16,
              opacity: stitchIn,
            }}
          >
            <div style={{height: 2, flex: 1, background: COLORS.khakiLine}} />
            <span
              style={{
                padding: '8px 22px',
                borderRadius: 999,
                background: COLORS.khaki,
                color: COLORS.inkDark,
                fontSize: 24,
                fontWeight: 900,
              }}
            >
              蔡伦 · 按时间中点精确锁扣对齐
            </span>
            <div style={{height: 2, flex: 1, background: COLORS.khakiLine}} />
          </div>

          {/* New: Cailun Stitched */}
          <div
            style={{
              background: COLORS.cream,
              border: `2.5px solid ${COLORS.khaki}`,
              borderRadius: 26,
              padding: '28px 32px',
              opacity: stitchIn,
              transform: `translateY(${(1 - stitchIn) * 44}px)`,
              boxShadow: '0 24px 64px rgba(2, 22, 40, 0.5)',
            }}
          >
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18}}>
              <span
                style={{
                  padding: '6px 16px',
                  borderRadius: 10,
                  background: '#1C547A',
                  color: COLORS.white,
                  fontSize: 25,
                  fontWeight: 800,
                }}
              >
                现在 · 蔡伦图文缝合
              </span>
              <span style={{fontFamily: MONO_FONT, fontSize: 22, color: '#1C547A', fontWeight: 700}}>
                00:14:22 ↔ 中点对齐
              </span>
            </div>

            {/* Blackboard mini preview + OCR + Verbatim */}
            <div
              style={{
                background: '#132A3E',
                borderRadius: 16,
                padding: '20px 24px',
                color: '#F2EFE9',
                marginBottom: 16,
                border: '1px solid #2A5678',
              }}
            >
              <div style={{fontSize: 19, color: COLORS.khaki, fontFamily: MONO_FONT, marginBottom: 8}}>
                [ 高清板书原图 · frame_0142.jpg ]
              </div>
              <div style={{fontFamily: MONO_FONT, fontSize: 28, fontWeight: 700, letterSpacing: 1}}>
                Loss = -Σ y_i · log(p_i) + λ‖θ‖²
              </div>
              <div style={{fontSize: 21, color: '#A9CBE0', marginTop: 6}}>
                ① 交叉熵项（主目标）  →  ② L2 正则项（防过拟合）
              </div>
            </div>

            <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14}}>
              <div style={{background: '#FFFFFF', borderRadius: 14, padding: '16px 18px', border: '1px solid #D9E2EC'}}>
                <div style={{fontSize: 20, color: '#1C547A', fontWeight: 800, marginBottom: 6}}>板书原文 + 要点</div>
                <div style={{fontSize: 22, color: '#102A43', lineHeight: 1.5}}>
                  完整保留推导公式与 L2 正则约束关系
                </div>
              </div>
              <div style={{background: '#FFFFFF', borderRadius: 14, padding: '16px 18px', border: '1px solid #D9E2EC'}}>
                <div style={{fontSize: 20, color: '#1C547A', fontWeight: 800, marginBottom: 6}}>老师逐字原话</div>
                <div style={{fontSize: 22, color: '#486581', lineHeight: 1.5}}>
                  按时间中点自动贴在对应黑板下方，可折叠扫读
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* BEAT 2: Authentic Offline HTML E-Book (Original #F4F7FA / #1C547A UI) */}
      {switchToHtml > 0.02 && (
        <div
          style={{
            position: 'absolute',
            top: 292,
            left: 52,
            right: 52,
            height: 1210,
            background: '#F4F7FA',
            borderRadius: 28,
            overflow: 'hidden',
            border: '2px solid rgba(255,255,255,0.65)',
            boxShadow: '0 32px 84px rgba(2, 22, 40, 0.65)',
            opacity: switchToHtml,
            transform: `translateY(${(1 - switchToHtml) * 56}px)`,
          }}
        >
          {/* Browser Chrome */}
          <div
            style={{
              height: 68,
              background: '#E6EEF5',
              borderBottom: '1px solid #CBD7E3',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '0 24px',
            }}
          >
            <div style={{display: 'flex', gap: 10}}>
              <div style={{width: 14, height: 14, borderRadius: '50%', background: '#E06C62'}} />
              <div style={{width: 14, height: 14, borderRadius: '50%', background: '#E5B567'}} />
              <div style={{width: 14, height: 14, borderRadius: '50%', background: '#7CC69E'}} />
            </div>
            <div
              style={{
                background: '#FFFFFF',
                borderRadius: 10,
                padding: '7px 22px',
                fontFamily: MONO_FONT,
                fontSize: 20,
                color: '#123B59',
                border: '1px solid #D9E2EC',
              }}
            >
              file:///课程讲义/第03讲_核心公式.html
            </div>
            <div style={{fontSize: 20, color: '#1C547A', fontWeight: 700}}>离线可读</div>
          </div>

          {/* Authentic 10_export_html.py Layout: Left Sidebar + Main Reading Area */}
          <div style={{display: 'flex', height: 1142}}>
            {/* Left TOC Sidebar */}
            <div
              style={{
                width: 245,
                background: '#FFFFFF',
                borderRight: '1px solid #D9E2EC',
                padding: '24px 18px',
                display: 'flex',
                flexDirection: 'column',
                gap: 12,
              }}
            >
              <div style={{fontSize: 21, fontWeight: 800, color: '#123B59', marginBottom: 6}}>
                ← 返回全课总览
              </div>
              <div style={{fontSize: 18, color: '#486581', fontWeight: 700}}>本课目录</div>
              {['01 课前导入', '02 损失函数推导', '03 正则项拆解', '04 工程调参避坑', '05 全课总结'].map(
                (item, idx) => (
                  <div
                    key={item}
                    style={{
                      padding: '10px 12px',
                      borderRadius: 10,
                      background: idx === 1 ? '#EEF4F8' : 'transparent',
                      color: idx === 1 ? '#1C547A' : '#486581',
                      fontSize: 19,
                      fontWeight: idx === 1 ? 800 : 500,
                    }}
                  >
                    {item}
                  </div>
                )
              )}
            </div>

            {/* Right Main Reading Content */}
            <div style={{flex: 1, padding: '24px 28px', display: 'flex', flexDirection: 'column', gap: 18}}>
              {/* Toolbar */}
              <div style={{display: 'flex', gap: 10}}>
                <div
                  style={{
                    flex: 1,
                    background: '#FFFFFF',
                    border: '1px solid #D9E2EC',
                    borderRadius: 10,
                    padding: '10px 16px',
                    fontSize: 19,
                    color: '#627D98',
                  }}
                >
                  🔍 搜索板书 / 要点 / 老师原话...
                </div>
                <div
                  style={{
                    background: '#1C547A',
                    color: '#FFFFFF',
                    borderRadius: 10,
                    padding: '10px 16px',
                    fontSize: 18,
                    fontWeight: 700,
                  }}
                >
                  存 PDF
                </div>
              </div>

              {/* Section Card */}
              <div
                style={{
                  background: '#FFFFFF',
                  borderRadius: 18,
                  border: '1px solid #D9E2EC',
                  padding: '24px 26px',
                  boxShadow: '0 6px 20px rgba(16,42,67,0.06)',
                }}
              >
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14}}>
                  <span style={{fontSize: 28, fontWeight: 800, color: '#102A43'}}>
                    02. 损失函数与正则项推导
                  </span>
                  <span
                    style={{
                      fontFamily: MONO_FONT,
                      fontSize: 18,
                      color: '#1C547A',
                      background: '#EEF4F8',
                      padding: '4px 10px',
                      borderRadius: 8,
                    }}
                  >
                    14:22
                  </span>
                </div>

                {/* Clickable Blackboard Image */}
                <div
                  style={{
                    background: '#132A3E',
                    borderRadius: 14,
                    padding: '24px 26px',
                    color: '#F2EFE9',
                    marginBottom: 18,
                    border: '2px solid #1C547A',
                    position: 'relative',
                  }}
                >
                  <div style={{fontFamily: MONO_FONT, fontSize: 17, color: COLORS.khaki, marginBottom: 8}}>
                    高清板书原图（点击放大）
                  </div>
                  <div style={{fontFamily: MONO_FONT, fontSize: 27, fontWeight: 800}}>
                    L(θ) = -Σ y_i log(p_i) + λ‖θ‖₂²
                  </div>
                  <div style={{fontSize: 19, color: '#A9CBE0', marginTop: 8}}>
                    梯度更新：θ ← θ - η(∇L_ce + 2λθ)
                  </div>
                </div>

                {/* Summary bullets */}
                <div style={{fontSize: 21, fontWeight: 800, color: '#123B59', marginBottom: 8}}>核心要点提炼</div>
                <div style={{fontSize: 20, color: '#334E68', lineHeight: 1.65, marginBottom: 16}}>
                  • 交叉熵负责贴合训练分布，L2 正则通过权重衰减抑制过拟合
                  <br />• 学习率 η 与正则系数 λ 需联动调整，避免震荡
                </div>

                {/* Collapsible Verbatim Speech */}
                <div
                  style={{
                    background: '#F4F7FA',
                    borderRadius: 12,
                    padding: '12px 16px',
                    fontSize: 20,
                    fontWeight: 700,
                    color: '#1C547A',
                  }}
                >
                  ▸ 展开老师逐字原话（默认折叠，扫读更清爽）
                </div>
              </div>
            </div>
          </div>

          {/* Cursor & Click Ripple (T09a-ClickPath) */}
          {frame >= 450 && frame < 525 && (
            <div
              style={{
                position: 'absolute',
                left: cursorX - 52,
                top: cursorY - 292,
                pointerEvents: 'none',
                zIndex: 20,
              }}
            >
              {clickRipple > 0 && clickRipple < 1 && (
                <div
                  style={{
                    position: 'absolute',
                    left: -34,
                    top: -34,
                    width: 68,
                    height: 68,
                    borderRadius: '50%',
                    border: `4px solid ${COLORS.khaki}`,
                    transform: `scale(${0.4 + clickRipple * 1.4})`,
                    opacity: 1 - clickRipple,
                  }}
                />
              )}
              <svg width="44" height="44" viewBox="0 0 24 24" fill="none">
                <path
                  d="M4 2L19 12.5L12 14L9 21L4 2Z"
                  fill="#FFFFFF"
                  stroke="#021628"
                  strokeWidth="2"
                />
              </svg>
            </div>
          )}

          {/* Lightbox Zoom Overlay */}
          {lightboxOpen > 0.02 && (
            <div
              style={{
                position: 'absolute',
                inset: 0,
                background: `rgba(2, 22, 40, ${0.84 * lightboxOpen})`,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                padding: 40,
                zIndex: 30,
              }}
            >
              <div
                style={{
                  width: '100%',
                  background: '#132A3E',
                  border: `3px solid ${COLORS.khaki}`,
                  borderRadius: 24,
                  padding: '44px 40px',
                  color: '#FFFFFF',
                  transform: `scale(${0.72 + lightboxOpen * 0.28})`,
                  opacity: lightboxOpen,
                  boxShadow: '0 28px 80px rgba(0,0,0,0.65)',
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    marginBottom: 24,
                  }}
                >
                  <span style={{fontFamily: MONO_FONT, fontSize: 22, color: COLORS.khaki, fontWeight: 800}}>
                    灯箱高清放大 · 100% 原始分辨率
                  </span>
                  <span style={{fontSize: 22, color: COLORS.sage, fontWeight: 700}}>小字公式清晰可读</span>
                </div>
                <div style={{fontFamily: MONO_FONT, fontSize: 40, fontWeight: 800, lineHeight: 1.4, marginBottom: 20}}>
                  L(θ) = -Σ y_i · log(p_i) + λ‖θ‖₂²
                </div>
                <div style={{fontFamily: MONO_FONT, fontSize: 32, color: '#A9CBE0', lineHeight: 1.5}}>
                  ∇L(θ) = ∇L_ce(θ) + 2λθ
                  <br />θ_new = (1 - 2ηλ)θ - η∇L_ce
                </div>
              </div>

              {/* Multi-episode Course Overview Badge */}
              <div
                style={{
                  marginTop: 28,
                  padding: '18px 30px',
                  borderRadius: 18,
                  background: COLORS.khaki,
                  color: COLORS.inkDark,
                  fontSize: 26,
                  fontWeight: 900,
                  opacity: overviewBadge,
                  transform: `translateY(${(1 - overviewBadge) * 24}px)`,
                  boxShadow: '0 14px 36px rgba(0,0,0,0.45)',
                }}
              >
                📚 多集自动汇总 → 00_全课速通总览.html（跨集搜词直达章节）
              </div>
            </div>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};
