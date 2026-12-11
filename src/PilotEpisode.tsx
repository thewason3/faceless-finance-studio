import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { THEME } from "./theme";
import { ParallaxStage } from "./components/ParallaxStage";
import { ProtagonistRig } from "./components/ProtagonistRig";
import { SecondaryCharacter } from "./components/SecondaryCharacter";
import {
  CasinoEdgeChart,
  EditorialSubtitle,
  FallingChipsOverlay,
} from "./components/FinanceWidgets";

interface PilotEpisodeProps {
  hasVoice?: boolean;
}

export const PilotEpisode: React.FC<PilotEpisodeProps> = ({ hasVoice = false }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;

  // Scene cross-fades (480 frames = 16s @ 30fps)
  const s1Opacity = interpolate(frame, [0, 10, 148, 162], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const s2Opacity = interpolate(frame, [150, 164, 326, 340], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const s3Opacity = interpolate(frame, [330, 344], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Scene 1 timings
  const proEnter1 = spring({
    frame: frame - 8,
    fps,
    config: { damping: 14, stiffness: 105 },
  });
  const hookPop = spring({
    frame: frame - 18,
    fps,
    config: { damping: 13, stiffness: 115 },
  });

  // Scene 2 timings
  const s2Frame = Math.max(0, frame - 152);
  const gamblerEnter = spring({
    frame: s2Frame - 6,
    fps,
    config: { damping: 13, stiffness: 110 },
  });

  // Scene 3 timings
  const s3Frame = Math.max(0, frame - 332);
  const proEnter3 = spring({
    frame: s3Frame - 6,
    fps,
    config: { damping: 13, stiffness: 105 },
  });
  const wealthLine = interpolate(s3Frame, [16, 105], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const outroPop = spring({
    frame: s3Frame - 24,
    fps,
    config: { damping: 14, stiffness: 110 },
  });

  return (
    <AbsoluteFill style={{ backgroundColor: THEME.bgMidnight, fontFamily: THEME.fontFamily }}>
      {/* ==================== AUDIO & SFX LAYER ==================== */}
      <Audio src={staticFile("audio/ambient_bed.wav")} volume={0.18} />
      {hasVoice && <Audio src={staticFile("audio/voice.mp3")} volume={1} />}

      <Sequence from={4} durationInFrames={30}>
        <Audio src={staticFile("audio/whoosh.wav")} volume={0.45} />
      </Sequence>
      <Sequence from={32} durationInFrames={24}>
        <Audio src={staticFile("audio/chip.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={152} durationInFrames={30}>
        <Audio src={staticFile("audio/whoosh.wav")} volume={0.5} />
      </Sequence>
      <Sequence from={168} durationInFrames={20}>
        <Audio src={staticFile("audio/pop.wav")} volume={0.45} />
      </Sequence>
      <Sequence from={190} durationInFrames={24}>
        <Audio src={staticFile("audio/chip.wav")} volume={0.45} />
      </Sequence>
      <Sequence from={332} durationInFrames={30}>
        <Audio src={staticFile("audio/whoosh.wav")} volume={0.5} />
      </Sequence>
      <Sequence from={356} durationInFrames={60}>
        <Audio src={staticFile("audio/rise.wav")} volume={0.42} />
      </Sequence>

      {/* ==================== SCENE 1: CASINO HOOK ==================== */}
      {s1Opacity > 0.001 && (
        <AbsoluteFill style={{ opacity: s1Opacity }}>
          <ParallaxStage
            backgroundSrc="backgrounds/casino_floor.jpg"
            startScale={1.06}
            endScale={1.16}
            panX={[0, -34]}
            panY={[0, -10]}
            darken={0.26}
            durationFrames={160}
            localFrame={frame}
          >
            {/* Protagonist in Foreground */}
            <svg
              width={width}
              height={height}
              viewBox={`0 0 ${width} ${height}`}
              style={{ position: "absolute", inset: 0 }}
            >
              <g
                transform={`translate(${interpolate(proEnter1, [0, 1], [-180, 0])}, 0)`}
              >
                <ProtagonistRig
                  x={isVertical ? width * 0.5 : 310}
                  y={isVertical ? height * 0.62 : 475}
                  scale={isVertical ? 2.15 : 1.38}
                  emotion={frame > 85 ? "skeptical" : "confident"}
                  pose={frame > 30 ? "holding_chip" : "explaining"}
                  talking={frame > 18 && frame < 145}
                  lookX={frame > 85 ? 3 : 2}
                />
              </g>
            </svg>

            {/* Editorial Hook Title */}
            <div
              style={{
                position: "absolute",
                left: isVertical ? 64 : 550,
                right: isVertical ? 64 : 72,
                top: isVertical ? 170 : 148,
                display: "flex",
                flexDirection: "column",
                gap: 14,
                transform: `translateY(${(1 - hookPop) * 36}px)`,
                opacity: hookPop,
              }}
            >
              <div
                style={{
                  alignSelf: "flex-start",
                  background: "rgba(16, 185, 129, 0.18)",
                  border: `2px solid ${THEME.emeraldBright}`,
                  color: THEME.emeraldBright,
                  padding: "6px 18px",
                  borderRadius: 999,
                  fontSize: isVertical ? 22 : 16,
                  fontWeight: 800,
                  letterSpacing: 2.2,
                }}
              >
                MATEMÁTICA DEL DINERO
              </div>
              <div
                style={{
                  fontSize: isVertical ? 76 : 68,
                  fontWeight: 900,
                  color: THEME.cream,
                  lineHeight: 1.02,
                  letterSpacing: -1.8,
                  textShadow: "0 12px 34px rgba(0,0,0,0.65)",
                }}
              >
                ¿CREES QUE ES <span style={{ color: THEME.goldBright }}>SUERTE</span>?
              </div>
              <div
                style={{
                  fontSize: isVertical ? 32 : 25,
                  fontWeight: 600,
                  color: "#CBD5E1",
                  maxWidth: 620,
                  textShadow: "0 6px 20px rgba(0,0,0,0.65)",
                }}
              >
                En el casino, el resultado se calculó antes de que tocaras la mesa.
              </div>
            </div>

            <EditorialSubtitle
              text="El casino no apuesta contra ti... cobra un impuesto a la impaciencia."
              highlight="impuesto a la impaciencia"
              isVertical={isVertical}
            />
          </ParallaxStage>
        </AbsoluteFill>
      )}

      {/* ==================== SCENE 2: GAMBLER vs HOUSE MATH ==================== */}
      {s2Opacity > 0.001 && (
        <AbsoluteFill style={{ opacity: s2Opacity }}>
          <ParallaxStage
            backgroundSrc="backgrounds/casino_floor.jpg"
            startScale={1.18}
            endScale={1.26}
            panX={[-35, -5]}
            panY={[-12, 6]}
            blurPx={3}
            darken={0.44}
            durationFrames={190}
            localFrame={s2Frame}
          >
            <svg
              width={width}
              height={height}
              viewBox={`0 0 ${width} ${height}`}
              style={{ position: "absolute", inset: 0 }}
            >
              {/* Falling chips behind the gambler */}
              {!isVertical && <FallingChipsOverlay localFrame={s2Frame} />}

              {/* Secondary Character: The Gambler */}
              <g
                transform={`translate(${interpolate(gamblerEnter, [0, 1], [-160, 0])}, 0)`}
              >
                <SecondaryCharacter
                  x={isVertical ? width * 0.28 : 225}
                  y={isVertical ? height * 0.7 : 495}
                  scale={isVertical ? 1.55 : 1.15}
                  role="gambler"
                  mood={s2Frame < 45 ? "hyped" : s2Frame < 105 ? "worried" : "shocked"}
                />
              </g>

              {/* Protagonist explaining & pointing to the math chart */}
              <ProtagonistRig
                x={isVertical ? width * 0.72 : 475}
                y={isVertical ? height * 0.69 : 485}
                scale={isVertical ? 1.65 : 1.24}
                emotion={s2Frame > 80 ? "serious" : "confident"}
                pose="pointing"
                talking={s2Frame > 10 && s2Frame < 170}
                lookX={4}
                lookY={-2}
              />
            </svg>

            {/* Floating Editorial Chart */}
            <div
              style={{
                position: "absolute",
                right: isVertical ? 56 : 64,
                left: isVertical ? 56 : undefined,
                top: isVertical ? 140 : 122,
              }}
            >
              <CasinoEdgeChart localFrame={s2Frame} compact={isVertical} />
            </div>

            <EditorialSubtitle
              text="Ese 5.2% de ventaja de la casa destruye cualquier racha a largo plazo."
              highlight="5.2% de ventaja"
              isVertical={isVertical}
            />
          </ParallaxStage>
        </AbsoluteFill>
      )}

      {/* ==================== SCENE 3: FINANCE SKYLINE FINALE ==================== */}
      {s3Opacity > 0.001 && (
        <AbsoluteFill style={{ opacity: s3Opacity }}>
          <ParallaxStage
            backgroundSrc="backgrounds/finance_city.jpg"
            startScale={1.05}
            endScale={1.15}
            panX={[12, -24]}
            panY={[6, -12]}
            darken={0.32}
            durationFrames={150}
            localFrame={s3Frame}
          >
            {/* Glowing Emerald Rising Wealth Line across the Skyline */}
            <svg
              width={width}
              height={height}
              viewBox={`0 0 ${width} ${height}`}
              style={{ position: "absolute", inset: 0 }}
            >
              <defs>
                <linearGradient id="wealthGlow" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor={THEME.emerald} />
                  <stop offset="100%" stopColor={THEME.goldBright} />
                </linearGradient>
              </defs>
              <path
                d={
                  isVertical
                    ? "M 80 1120 L 290 1040 L 470 1060 L 690 860 L 840 790 L 1010 560"
                    : "M 540 535 L 700 470 L 820 490 L 965 345 L 1090 300 L 1220 155"
                }
                fill="none"
                stroke="url(#wealthGlow)"
                strokeWidth={8}
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray="1100"
                strokeDashoffset={1100 * (1 - wealthLine)}
                opacity={0.9}
              />

              {/* Protagonist Hero Outro */}
              <g
                transform={`translate(${interpolate(proEnter3, [0, 1], [-150, 0])}, 0)`}
              >
                <ProtagonistRig
                  x={isVertical ? width * 0.5 : 300}
                  y={isVertical ? height * 0.65 : 478}
                  scale={isVertical ? 2.1 : 1.4}
                  emotion="smirk"
                  pose="arms_crossed"
                  talking={s3Frame > 14 && s3Frame < 125}
                  lookX={2}
                />
              </g>
            </svg>

            {/* Closing Brand Card */}
            <div
              style={{
                position: "absolute",
                left: isVertical ? 64 : 560,
                right: isVertical ? 64 : 74,
                top: isVertical ? 165 : 155,
                background: THEME.bgCard,
                border: `2px solid rgba(16, 185, 129, 0.5)`,
                borderRadius: 26,
                padding: isVertical ? "32px 34px" : "28px 34px",
                transform: `translateY(${(1 - outroPop) * 32}px)`,
                opacity: outroPop,
                boxShadow: "0 24px 60px rgba(0,0,0,0.55)",
              }}
            >
              <div
                style={{
                  fontSize: isVertical ? 20 : 15,
                  fontWeight: 800,
                  color: THEME.goldBright,
                  letterSpacing: 2.2,
                  marginBottom: 10,
                }}
              >
                FACELESS FINANCE STUDIO · HÍBRIDO PRO
              </div>
              <div
                style={{
                  fontSize: isVertical ? 54 : 46,
                  fontWeight: 900,
                  color: THEME.cream,
                  lineHeight: 1.08,
                  letterSpacing: -1.2,
                  marginBottom: 12,
                }}
              >
                Domina las probabilidades,{" "}
                <span style={{ color: THEME.emeraldBright }}>no las apuestes.</span>
              </div>
              <div
                style={{
                  fontSize: isVertical ? 24 : 19,
                  fontWeight: 500,
                  color: "#CBD5E1",
                }}
              >
                Paisajes Flat 2D + Personajes articulados + Gráficas animadas
              </div>
            </div>
          </ParallaxStage>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
