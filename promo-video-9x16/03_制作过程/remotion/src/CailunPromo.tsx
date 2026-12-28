import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {SUBTITLES} from './subtitles';
import {COLORS, FONT_FAMILY} from './theme';
import {Scene01Hook} from './scenes/Scene01Hook';
import {Scene02Split} from './scenes/Scene02Split';
import {Scene03Pipeline} from './scenes/Scene03Pipeline';
import {Scene04Evidence} from './scenes/Scene04Evidence';
import {Scene05Details} from './scenes/Scene05Details';
import {Scene06Outro} from './scenes/Scene06Outro';

export const TOTAL_FRAMES = 3114; // 103.78s @ 30fps

const SceneWrapper: React.FC<{duration: number; isFirst?: boolean; isLast?: boolean; children: React.ReactNode}> = ({
  duration,
  isFirst = false,
  isLast = false,
  children,
}) => {
  const frame = useCurrentFrame();
  const fadeIn = isFirst ? 1 : interpolate(frame, [0, 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const fadeOut = isLast
    ? 1
    : interpolate(frame, [duration - 10, duration], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{opacity: Math.min(fadeIn, fadeOut)}}>{children}</AbsoluteFill>;
};

const SubtitleOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  const active = SUBTITLES.find((c) => frame >= c.startFrame && frame <= c.endFrame + 4);
  if (!active) return null;

  return (
    <div
      style={{
        position: 'absolute',
        left: 56,
        right: 56,
        bottom: 108,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 100,
      }}
    >
      <div
        style={{
          maxWidth: 940,
          padding: '16px 32px',
          borderRadius: 20,
          background: 'rgba(2, 22, 40, 0.82)',
          border: `1.5px solid rgba(220, 203, 186, 0.38)`,
          color: COLORS.white,
          fontFamily: FONT_FAMILY,
          fontSize: 40,
          fontWeight: 800,
          lineHeight: 1.35,
          textAlign: 'center',
          letterSpacing: 1,
          boxShadow: '0 12px 36px rgba(0, 0, 0, 0.5)',
        }}
      >
        {active.text}
      </div>
    </div>
  );
};

export const CailunPromo: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const progressPct = (frame / Math.max(1, durationInFrames - 1)) * 100;

  return (
    <AbsoluteFill style={{backgroundColor: COLORS.bgDeep}}>
      {/* Full User Voiceover + BGM MP3 */}
      <Audio src={staticFile('voiceover.mp3')} />

      {/* S01: 0..330 (0.0s..11.0s) */}
      <Sequence from={0} durationInFrames={336}>
        <SceneWrapper duration={336} isFirst>
          <Scene01Hook />
        </SceneWrapper>
      </Sequence>

      {/* S02: 330..861 (11.0s..28.7s) */}
      <Sequence from={330} durationInFrames={537}>
        <SceneWrapper duration={537}>
          <Scene02Split />
        </SceneWrapper>
      </Sequence>

      {/* S03: 861..1572 (28.7s..52.4s) */}
      <Sequence from={861} durationInFrames={717}>
        <SceneWrapper duration={717}>
          <Scene03Pipeline />
        </SceneWrapper>
      </Sequence>

      {/* S04: 1572..2274 (52.4s..75.8s) */}
      <Sequence from={1572} durationInFrames={708}>
        <SceneWrapper duration={708}>
          <Scene04Evidence />
        </SceneWrapper>
      </Sequence>

      {/* S05: 2274..2679 (75.8s..89.3s) */}
      <Sequence from={2274} durationInFrames={411}>
        <SceneWrapper duration={411}>
          <Scene05Details />
        </SceneWrapper>
      </Sequence>

      {/* S06: 2679..3114 (89.3s..103.78s) */}
      <Sequence from={2679} durationInFrames={435}>
        <SceneWrapper duration={435} isLast>
          <Scene06Outro />
        </SceneWrapper>
      </Sequence>

      {/* Subtle Top Reading Progress Bar */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          background: 'rgba(255,255,255,0.1)',
          zIndex: 120,
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: '100%',
            background: COLORS.khaki,
          }}
        />
      </div>

      {/* Synced Burned-in Subtitles */}
      <SubtitleOverlay />
    </AbsoluteFill>
  );
};
