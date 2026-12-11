import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { THEME } from "../theme";

interface ParallaxStageProps {
  backgroundSrc: string;
  startScale?: number;
  endScale?: number;
  panX?: [number, number];
  panY?: [number, number];
  blurPx?: number;
  darken?: number;
  durationFrames?: number;
  localFrame?: number;
  children?: React.ReactNode;
}

const fract = (n: number) => n - Math.floor(n);

const PARTICLES = Array.from({ length: 24 }, (_, i) => ({
  x: fract(Math.sin(i * 91.7 + 12.3) * 43758.5453) * 100,
  y: fract(Math.sin(i * 213.5 + 47.1) * 43758.5453) * 100,
  size: 2.5 + fract(Math.sin(i * 311.2) * 1000) * 4.5,
  speed: 0.14 + (i % 5) * 0.05,
  color: i % 3 === 0 ? THEME.goldBright : THEME.emeraldBright,
}));

export const ParallaxStage: React.FC<ParallaxStageProps> = ({
  backgroundSrc,
  startScale = 1.05,
  endScale = 1.15,
  panX = [0, -28],
  panY = [0, -10],
  blurPx = 0,
  darken = 0.28,
  durationFrames = 160,
  localFrame,
  children,
}) => {
  const globalFrame = useCurrentFrame();
  const f = typeof localFrame === "number" ? localFrame : globalFrame;

  const scale = interpolate(f, [0, durationFrames], [startScale, endScale], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const tx = interpolate(f, [0, durationFrames], panX, {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const ty = interpolate(f, [0, durationFrames], panY, {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: THEME.bgMidnight }}>
      {/* Generated Flat 2D Background with Ken Burns Camera */}
      <Img
        src={staticFile(backgroundSrc)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          filter: blurPx > 0 ? `blur(${blurPx}px)` : undefined,
        }}
      />

      {/* Atmospheric gradient + vignette for crisp foreground contrast */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 42%, rgba(9,15,36,${darken * 0.45}) 0%, rgba(9,15,36,${darken + 0.34}) 100%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(9,15,36,0.35) 0%, rgba(9,15,36,0) 35%, rgba(9,15,36,0.68) 100%)",
        }}
      />

      {/* Ambient floating gold & emerald dust particles */}
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        {PARTICLES.map((p, idx) => {
          const py = ((p.y - f * p.speed) % 100 + 100) % 100;
          const opacity = 0.16 + 0.35 * (0.5 + 0.5 * Math.sin(f * 0.08 + idx));
          return (
            <div
              key={idx}
              style={{
                position: "absolute",
                left: `${p.x}%`,
                top: `${py}%`,
                width: p.size,
                height: p.size,
                borderRadius: "50%",
                backgroundColor: p.color,
                opacity,
                boxShadow: `0 0 ${p.size * 2.5}px ${p.color}`,
              }}
            />
          );
        })}
      </AbsoluteFill>

      {children}
    </AbsoluteFill>
  );
};
