import React from "react";
import { useCurrentFrame } from "remotion";
import { THEME } from "../theme";

export type SecondaryRole = "gambler" | "banker";
export type SecondaryMood = "hyped" | "worried" | "shocked" | "smug";

interface SecondaryCharacterProps {
  x: number;
  y: number;
  scale?: number;
  flipX?: boolean;
  role?: SecondaryRole;
  mood?: SecondaryMood;
}

export const SecondaryCharacter: React.FC<SecondaryCharacterProps> = ({
  x,
  y,
  scale = 1,
  flipX = false,
  role = "gambler",
  mood = "hyped",
}) => {
  const frame = useCurrentFrame();

  const bounce =
    mood === "hyped"
      ? -Math.abs(Math.sin(frame * 0.3)) * 10
      : mood === "shocked"
      ? Math.sin(frame * 0.9) * 3
      : Math.sin(frame * 0.12) * 2;

  const isGambler = role === "gambler";
  const topColor = isGambler ? "#DC2626" : "#334155";
  const topDark = isGambler ? "#991B1B" : "#1E293B";

  const leftArmRot =
    mood === "hyped"
      ? -135 + Math.sin(frame * 0.4) * 16
      : mood === "shocked"
      ? -120
      : 12;
  const rightArmRot =
    mood === "hyped"
      ? 135 - Math.sin(frame * 0.4) * 16
      : mood === "shocked"
      ? 120
      : -18;

  return (
    <g
      transform={`translate(${x}, ${y + bounce}) scale(${flipX ? -scale : scale}, ${scale})`}
    >
      {/* Ground shadow */}
      <ellipse cx="0" cy="195" rx="76" ry="15" fill="#020617" opacity="0.5" />

      {/* Arms */}
      <g transform={`translate(-48, 22) rotate(${leftArmRot})`}>
        <rect x="-14" y="-8" width="28" height="96" rx="14" fill={topDark} />
        <circle cx="0" cy="96" r="12" fill="#E6B28E" />
      </g>
      <g transform={`translate(48, 22) rotate(${rightArmRot})`}>
        <rect x="-14" y="-8" width="28" height="96" rx="14" fill={topColor} />
        <circle cx="0" cy="96" r="12" fill="#F2C09C" />
      </g>

      {/* Legs */}
      <rect x="-38" y="120" width="32" height="76" rx="12" fill="#1E293B" />
      <rect x="6" y="120" width="32" height="76" rx="12" fill="#0F172A" />

      {/* Hoodie or Suit Torso */}
      <path
        d="M -56 18 C -56 -2, -38 -12, 0 -12 C 38 -12, 56 -2, 56 18 L 50 132 C 50 142, 42 148, 30 148 L -30 148 C -42 148, -50 142, -50 132 Z"
        fill={topColor}
      />

      {isGambler ? (
        <>
          {/* Hoodie strings + front pocket */}
          <line x1="-12" y1="-2" x2="-14" y2="42" stroke="#FEE2E2" strokeWidth="3.5" strokeLinecap="round" />
          <line x1="12" y1="-2" x2="14" y2="42" stroke="#FEE2E2" strokeWidth="3.5" strokeLinecap="round" />
          <path d="M -34 92 L 34 92 L 40 134 L -40 134 Z" fill={topDark} opacity="0.55" />
        </>
      ) : (
        <>
          <polygon points="-20,-10 20,-10 0,52" fill="#F8FAFC" />
          <polygon points="-5,0 5,0 8,48 0,58 -8,48" fill={THEME.crimson} />
        </>
      )}

      {/* Neck + Head */}
      <rect x="-12" y="-32" width="24" height="24" rx="8" fill="#DF9F77" />
      <g transform="translate(0, -32)">
        <rect x="-38" y="-80" width="76" height="86" rx="32" fill="#F2C09C" />

        {/* Cap for Gambler, slick hair for Banker */}
        {isGambler ? (
          <g>
            <path d="M -40 -52 C -40 -86, -18 -98, 4 -96 C 28 -94, 42 -80, 40 -52 Z" fill="#1E293B" />
            <rect x="-44" y="-58" width="96" height="12" rx="6" fill="#0F172A" />
          </g>
        ) : (
          <path d="M -38 -52 C -38 -84, -14 -96, 12 -94 C 34 -92, 42 -76, 38 -52 Z" fill="#475569" />
        )}

        {/* Eyes */}
        <g transform="translate(0, -34)">
          <circle cx="-14" cy="0" r={mood === "shocked" ? 9 : 7} fill="#FFFFFF" />
          <circle cx="-13" cy="0" r={mood === "shocked" ? 3 : 4} fill="#0F172A" />
          <circle cx="15" cy="0" r={mood === "shocked" ? 9 : 7} fill="#FFFFFF" />
          <circle cx="16" cy="0" r={mood === "shocked" ? 3 : 4} fill="#0F172A" />
        </g>

        {/* Eyebrows */}
        {mood === "worried" || mood === "shocked" ? (
          <>
            <line x1="-24" y1="-48" x2="-6" y2="-54" stroke="#0F172A" strokeWidth="3.5" strokeLinecap="round" />
            <line x1="6" y1="-54" x2="24" y2="-48" stroke="#0F172A" strokeWidth="3.5" strokeLinecap="round" />
          </>
        ) : (
          <>
            <line x1="-24" y1="-50" x2="-6" y2="-48" stroke="#0F172A" strokeWidth="3.5" strokeLinecap="round" />
            <line x1="6" y1="-48" x2="24" y2="-50" stroke="#0F172A" strokeWidth="3.5" strokeLinecap="round" />
          </>
        )}

        {/* Mouth */}
        {mood === "shocked" ? (
          <ellipse cx="0" cy="-6" rx="9" ry="12" fill="#7F1D1D" />
        ) : mood === "worried" ? (
          <path d="M -11 -2 Q 0 -10 11 -2" stroke="#7C2D12" strokeWidth="3.2" fill="none" strokeLinecap="round" />
        ) : (
          <path d="M -12 -8 Q 0 6 12 -8 Z" fill="#7F1D1D" />
        )}

        {/* Sweat drop when worried/shocked */}
        {(mood === "worried" || mood === "shocked") && (
          <path
            d={`M 34 ${-52 + ((frame * 0.8) % 16)} Q 40 ${-42 + ((frame * 0.8) % 16)} 34 ${-36 + ((frame * 0.8) % 16)} Q 28 ${-42 + ((frame * 0.8) % 16)} 34 ${-52 + ((frame * 0.8) % 16)} Z`}
            fill="#38BDF8"
            opacity="0.9"
          />
        )}
      </g>
    </g>
  );
};
