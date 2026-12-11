import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const SERIF = "'Georgia', 'Times New Roman', serif";
const SANS = "'Inter', 'Segoe UI', system-ui, sans-serif";

/** Translucent masking tape strip */
const MaskingTape: React.FC<{
  top?: number;
  left?: number;
  right?: number;
  rotate?: number;
  width?: number;
}> = ({ top = -14, left, right, rotate = -14, width = 92 }) => (
  <div
    style={{
      position: "absolute",
      top,
      left,
      right,
      width,
      height: 26,
      background: "rgba(244, 232, 193, 0.78)",
      borderLeft: "2px dashed rgba(180, 160, 120, 0.55)",
      borderRight: "2px dashed rgba(180, 160, 120, 0.55)",
      boxShadow: "0 2px 6px rgba(0,0,0,0.18)",
      transform: `rotate(${rotate}deg)`,
      pointerEvents: "none",
    }}
  />
);

/** Torn newspaper / editorial quote strip with animated highlighter */
const TornQuoteStrip: React.FC<{
  label: string;
  text: string;
  highlight: string;
  highlightColor: string;
  dark?: boolean;
  startFrame: number;
  rotate?: number;
}> = ({
  label,
  text,
  highlight,
  highlightColor,
  dark = false,
  startFrame,
  rotate = -1.5,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - startFrame);

  const pop = spring({
    frame: local,
    fps,
    config: { damping: 12, stiffness: 150 },
  });
  const hlWidth = interpolate(local, [12, 32], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  // 10fps stop-motion paper boil
  const step = Math.floor(frame / 3);
  const boilRot = Math.sin(step * 2.1) * 0.6;

  const parts = text.split(highlight);

  return (
    <div
      style={{
        position: "relative",
        background: dark ? "#18181B" : "#FAF5EA",
        color: dark ? "#FAF5EA" : "#18181B",
        padding: "18px 26px 20px",
        boxShadow: "0 14px 32px rgba(24, 18, 10, 0.34)",
        border: dark ? "2px solid #27272A" : "1.5px solid rgba(120, 100, 70, 0.25)",
        transform: `scale(${0.84 + pop * 0.16}) rotate(${rotate + boilRot}deg) translateY(${(1 - pop) * 28}px)`,
        opacity: pop,
        maxWidth: 490,
      }}
    >
      <MaskingTape top={-12} left={28} rotate={-11} width={78} />
      <MaskingTape top={-10} right={26} rotate={13} width={72} />

      <div
        style={{
          fontFamily: SANS,
          fontSize: 13,
          fontWeight: 900,
          letterSpacing: 2.2,
          color: dark ? "#FACC15" : "#B91C1C",
          marginBottom: 8,
          textTransform: "uppercase",
        }}
      >
        {label}
      </div>
      <div
        style={{
          fontFamily: SERIF,
          fontSize: 31,
          fontWeight: 800,
          lineHeight: 1.18,
          letterSpacing: -0.4,
        }}
      >
        {parts.length === 2 ? (
          <>
            {parts[0]}
            <span style={{ position: "relative", display: "inline-block", zIndex: 1 }}>
              <span
                style={{
                  position: "absolute",
                  left: -5,
                  right: -5,
                  bottom: dark ? 0 : 2,
                  height: dark ? "96%" : "44%",
                  width: `${hlWidth}%`,
                  background: highlightColor,
                  zIndex: -1,
                  opacity: dark ? 0.95 : 0.72,
                  transform: "rotate(-0.8deg)",
                }}
              />
              <span style={{ color: "#111827", padding: dark ? "0 4px" : 0 }}>{highlight}</span>
            </span>
            {parts[1]}
          </>
        ) : (
          text
        )}
      </div>
    </div>
  );
};

export const PaperCollageDemo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Authentic 10fps stop-motion step clock for tactile paper boil
  const step10 = Math.floor(frame / 3);
  const bgBoilX = Math.sin(step10 * 3.7) * 2.5;
  const bgBoilY = Math.cos(step10 * 2.9) * 2.5;

  // Dynamic 3D Camera Choreography across 3 beats (360 frames = 12s)
  // Beat 1 (0..115): Focus left on Young Man
  // Beat 2 (115..240): Whip-pan right to Old Man + Pocket Watch
  // Beat 3 (240..360): Pull back wide to frame both + Stamp Slam
  const camX = interpolate(
    frame,
    [0, 102, 126, 228, 258, 360],
    [130, 150, -135, -145, 0, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) }
  );
  const camY = interpolate(
    frame,
    [0, 102, 126, 228, 258, 360],
    [18, 28, 12, 22, 0, -6],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) }
  );
  const camScale = interpolate(
    frame,
    [0, 102, 126, 228, 258, 360],
    [1.14, 1.24, 1.22, 1.26, 1.0, 1.04],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) }
  );
  const camRotY = interpolate(
    frame,
    [0, 102, 126, 228, 258, 360],
    [3.5, 4.5, -4.0, -4.5, 0, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) }
  );

  // Stamp slam camera shake at frame 274
  const stampLocal = Math.max(0, frame - 272);
  const shakeDecay = Math.exp(-stampLocal * 0.28);
  const shakeX = frame >= 272 && frame < 292 ? Math.sin(frame * 3.1) * 10 * shakeDecay : 0;
  const shakeY = frame >= 272 && frame < 292 ? Math.cos(frame * 2.7) * 8 * shakeDecay : 0;

  // Paper unfold springs for each cutout
  const youngUnfold = spring({
    frame: frame - 4,
    fps,
    config: { damping: 12, stiffness: 120 },
  });
  const oldUnfold = spring({
    frame: frame - 114,
    fps,
    config: { damping: 12, stiffness: 120 },
  });
  const propUnfold = spring({
    frame: frame - 146,
    fps,
    config: { damping: 11, stiffness: 135 },
  });
  const stampSlam = spring({
    frame: frame - 270,
    fps,
    config: { damping: 10, stiffness: 220 },
  });

  // Stop-motion talking bob/tilt when each person speaks
  const youngSpeaking = frame > 14 && frame < 114;
  const oldSpeaking = frame > 124 && frame < 245;

  const youngTalkRot = youngSpeaking
    ? Math.sin(step10 * 1.9) * 3.2
    : Math.sin(step10 * 0.7) * 0.8;
  const youngTalkY = youngSpeaking ? -Math.abs(Math.sin(step10 * 1.9)) * 9 : 0;

  const oldTalkRot = oldSpeaking
    ? Math.sin(step10 * 1.6) * 2.8
    : Math.sin(step10 * 0.6 + 1.2) * 0.7;
  const oldTalkY = oldSpeaking ? -Math.abs(Math.sin(step10 * 1.6)) * 8 : 0;

  // Hand-drawn red arrow draw progress
  const arrowDraw = interpolate(frame, [42, 74], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const yarnDraw = interpolate(frame, [158, 198], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#D8C8AE",
        overflow: "hidden",
        perspective: 1400,
      }}
    >
      {/* ==================== PHYSICAL PAPER SFX ==================== */}
      <Sequence from={4} durationInFrames={20}>
        <Audio src={staticFile("collage/audio/paper_rip.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={18} durationInFrames={16}>
        <Audio src={staticFile("collage/audio/tape_snap.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={114} durationInFrames={20}>
        <Audio src={staticFile("collage/audio/paper_rip.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={146} durationInFrames={16}>
        <Audio src={staticFile("collage/audio/tape_snap.wav")} volume={0.6} />
      </Sequence>
      <Sequence from={270} durationInFrames={20}>
        <Audio src={staticFile("collage/audio/stamp_thud.wav")} volume={0.85} />
      </Sequence>

      {/* ==================== 3D CAMERA STAGE ==================== */}
      <AbsoluteFill
        style={{
          transform: `translate3d(${camX + shakeX}px, ${camY + shakeY}px, 0) scale(${camScale}) rotateY(${camRotY}deg)`,
          transformStyle: "preserve-3d",
        }}
      >
        {/* Crumpled Vintage Paper Background with 10fps Stop-Motion Boil */}
        <Img
          src={staticFile("collage/paper_bg.jpg")}
          style={{
            position: "absolute",
            inset: -40,
            width: "calc(100% + 80px)",
            height: "calc(100% + 80px)",
            objectFit: "cover",
            transform: `translate(${bgBoilX}px, ${bgBoilY}px)`,
          }}
        />

        {/* Subtle Vintage Editorial Grid Lines on the Paper */}
        <svg
          width={1280}
          height={720}
          viewBox="0 0 1280 720"
          style={{ position: "absolute", inset: 0, opacity: 0.14 }}
        >
          {Array.from({ length: 18 }, (_, i) => (
            <line
              key={`v${i}`}
              x1={i * 75}
              y1={0}
              x2={i * 75}
              y2={720}
              stroke="#5C4033"
              strokeWidth={1}
            />
          ))}
          {Array.from({ length: 10 }, (_, i) => (
            <line
              key={`h${i}`}
              x1={0}
              y1={i * 75}
              x2={1280}
              y2={i * 75}
              stroke="#5C4033"
              strokeWidth={1}
            />
          ))}
        </svg>

        {/* Hand-Drawn Red Marker Arrows & Connecting Thread */}
        <svg
          width={1280}
          height={720}
          viewBox="0 0 1280 720"
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
        >
          {/* Beat 1 hand-drawn arrow from Young Man */}
          <path
            d="M 385 330 Q 470 255 545 275"
            fill="none"
            stroke="#B91C1C"
            strokeWidth={5}
            strokeLinecap="round"
            strokeDasharray="240"
            strokeDashoffset={240 * (1 - arrowDraw)}
            opacity={frame < 130 ? 0.88 : 0.25}
          />
          {arrowDraw > 0.9 && (
            <path
              d="M 530 262 L 548 275 L 531 289"
              fill="none"
              stroke="#B91C1C"
              strokeWidth={5}
              strokeLinecap="round"
              strokeLinejoin="round"
              opacity={frame < 130 ? 0.88 : 0.25}
            />
          )}

          {/* Beat 2/3 red investigative string connecting Young Man -> Watch/Cash -> Old Man */}
          <path
            d="M 365 460 Q 505 510 640 465 Q 775 420 910 455"
            fill="none"
            stroke="#DC2626"
            strokeWidth={4}
            strokeDasharray="10 8"
            strokeDashoffset={620 * (1 - yarnDraw)}
            opacity={frame > 155 ? 0.82 : 0}
          />
          {yarnDraw > 0.15 && (
            <circle cx={365} cy={460} r={8} fill="#DC2626" stroke="#FAF5EA" strokeWidth={2.5} />
          )}
          {yarnDraw > 0.95 && (
            <circle cx={910} cy={455} r={8} fill="#DC2626" stroke="#FAF5EA" strokeWidth={2.5} />
          )}
        </svg>

        {/* ==================== YOUNG MAN TORN CUTOUT (LEFT) ==================== */}
        <div
          style={{
            position: "absolute",
            left: 65,
            bottom: -24,
            width: 365,
            transformOrigin: "bottom center",
            transform: `perspective(900px) rotateX(${(1 - youngUnfold) * 72}deg) translateY(${youngTalkY}px) rotate(${-2 + youngTalkRot}deg)`,
            opacity: youngUnfold,
            filter: "drop-shadow(10px 18px 18px rgba(30, 20, 10, 0.42))",
          }}
        >
          <Img
            src={staticFile("collage/young_man.png")}
            style={{ width: "100%", height: "auto", display: "block" }}
          />
        </div>

        {/* ==================== POCKET WATCH & CASH PROP (CENTER) ==================== */}
        {frame >= 144 && (
          <div
            style={{
              position: "absolute",
              left: 472,
              bottom: 58,
              width: 335,
              transformOrigin: "center center",
              transform: `scale(${propUnfold}) rotate(${interpolate(propUnfold, [0, 1], [-22, -4]) + Math.sin(step10 * 1.2) * 1.1}deg)`,
              opacity: propUnfold,
              filter: "drop-shadow(8px 16px 16px rgba(25, 18, 8, 0.38))",
            }}
          >
            <Img
              src={staticFile("collage/watch_bills.png")}
              style={{ width: "100%", height: "auto", display: "block" }}
            />
          </div>
        )}

        {/* ==================== WISE OLD MAN TORN CUTOUT (RIGHT) ==================== */}
        {frame >= 112 && (
          <div
            style={{
              position: "absolute",
              right: 52,
              bottom: -22,
              width: 390,
              transformOrigin: "bottom center",
              transform: `perspective(900px) rotateX(${(1 - oldUnfold) * 72}deg) translateY(${oldTalkY}px) rotate(${2 + oldTalkRot}deg)`,
              opacity: oldUnfold,
              filter: "drop-shadow(-10px 18px 18px rgba(30, 20, 10, 0.42))",
            }}
          >
            <Img
              src={staticFile("collage/old_man.png")}
              style={{ width: "100%", height: "auto", display: "block" }}
            />
          </div>
        )}

        {/* ==================== BEAT 1 QUOTE (YOUNG MAN) ==================== */}
        {frame >= 16 && frame < 134 && (
          <div
            style={{
              position: "absolute",
              left: 455,
              top: 132,
              opacity: interpolate(frame, [112, 128], [1, 0], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              }),
            }}
          >
            <TornQuoteStrip
              label="EL JOVEN · 24 AÑOS"
              text="¿Cuál es el secreto para hacerse rico rápido?"
              highlight="rico rápido"
              highlightColor="#FACC15"
              startFrame={16}
              rotate={-1.8}
            />
          </div>
        )}

        {/* ==================== BEAT 2 QUOTE (OLD MAN) ==================== */}
        {frame >= 124 && frame < 268 && (
          <div
            style={{
              position: "absolute",
              left: 335,
              top: 96,
              opacity: interpolate(frame, [248, 265], [1, 0], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              }),
            }}
          >
            <TornQuoteStrip
              label="EL ANCIANO · 72 AÑOS"
              text="Cambiaría toda mi fortuna... por tener tus 25 años."
              highlight="tus 25 años"
              highlightColor="#FACC15"
              dark
              startFrame={124}
              rotate={1.4}
            />
          </div>
        )}

        {/* ==================== BEAT 3 RUBBER INK STAMP ==================== */}
        {frame >= 268 && (
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: 108,
              transform: `translateX(-50%) scale(${interpolate(stampSlam, [0, 1], [2.4, 1])}) rotate(${-5 + Math.sin(step10 * 1.5) * 0.4}deg)`,
              opacity: stampSlam,
              border: "7px solid #B91C1C",
              borderRadius: 12,
              padding: "14px 34px",
              color: "#B91C1C",
              fontFamily: SANS,
              fontSize: 48,
              fontWeight: 900,
              letterSpacing: 3,
              textTransform: "uppercase",
              background: "rgba(250, 245, 234, 0.82)",
              boxShadow: "0 10px 24px rgba(0,0,0,0.22)",
              whiteSpace: "nowrap",
            }}
          >
            EL TIEMPO &gt; DINERO
          </div>
        )}
      </AbsoluteFill>

      {/* Subtle Paper Film Vignette Overlay */}
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background:
            "radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 56%, rgba(45, 28, 12, 0.38) 100%)",
        }}
      />

      {/* Beat 3 Clean Editorial Tag */}
      {frame >= 286 && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            bottom: 24,
            transform: "translateX(-50%)",
            background: "#18181B",
            color: "#FAF5EA",
            padding: "8px 20px",
            fontFamily: SANS,
            fontSize: 15,
            fontWeight: 800,
            letterSpacing: 2,
            whiteSpace: "nowrap",
            boxShadow: "0 8px 20px rgba(0,0,0,0.35)",
          }}
        >
          COLLAGE DE PAPEL · STOP-MOTION 100% CÓDIGO (REMOTION)
        </div>
      )}
    </AbsoluteFill>
  );
};
