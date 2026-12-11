import React from "react";
import { useCurrentFrame } from "remotion";
import { THEME } from "../theme";

export type ProtagonistEmotion =
  | "confident"
  | "skeptical"
  | "amazed"
  | "serious"
  | "smirk";

export type ProtagonistPose =
  | "idle"
  | "explaining"
  | "pointing"
  | "holding_chip"
  | "arms_crossed";

interface ProtagonistRigProps {
  x: number;
  y: number;
  scale?: number;
  flipX?: boolean;
  emotion?: ProtagonistEmotion;
  pose?: ProtagonistPose;
  talking?: boolean;
  /** Optional normalized audio amplitude 0..1 for real ElevenLabs lip-sync */
  audioLevel?: number;
  lookX?: number;
  lookY?: number;
  glasses?: boolean;
}

export const ProtagonistRig: React.FC<ProtagonistRigProps> = ({
  x,
  y,
  scale = 1,
  flipX = false,
  emotion = "confident",
  pose = "explaining",
  talking = false,
  audioLevel,
  lookX = 2.5,
  lookY = 0,
  glasses = true,
}) => {
  const frame = useCurrentFrame();

  // Subtle breathing & head cadence
  const breathY = Math.sin(frame * 0.11) * 2.5;
  const headTilt =
    emotion === "skeptical"
      ? -5 + Math.sin(frame * 0.09) * 1.5
      : pose === "explaining"
      ? Math.sin(frame * 0.16) * 3
      : Math.sin(frame * 0.08) * 1.5;

  // Natural blinking every ~85 frames
  const blinkCycle = frame % 86;
  const isBlinking = emotion !== "amazed" && blinkCycle >= 80 && blinkCycle <= 83;

  // Lip-sync mouth openness
  const mouthOpen =
    typeof audioLevel === "number"
      ? Math.min(1, Math.max(0, audioLevel))
      : talking
      ? Math.max(0, Math.sin(frame * 0.65) * 0.55 + Math.sin(frame * 1.1) * 0.45)
      : 0;

  // Articulated arm angles (degrees)
  const leftArmRot =
    pose === "explaining"
      ? 16 + Math.sin(frame * 0.22) * 10
      : pose === "pointing"
      ? 12 + Math.sin(frame * 0.12) * 3
      : pose === "holding_chip"
      ? 14 + Math.sin(frame * 0.12) * 3
      : 6 + Math.sin(frame * 0.1) * 2;

  const rightArmRot =
    pose === "pointing"
      ? -76 + Math.sin(frame * 0.22) * 5
      : pose === "holding_chip"
      ? -102 + Math.sin(frame * 0.18) * 6
      : pose === "explaining"
      ? -28 + Math.sin(frame * 0.26 + 1.2) * 14
      : -6 - Math.sin(frame * 0.1) * 2;

  // Eyebrow offsets by emotion
  const leftBrowY =
    emotion === "skeptical" ? -3 : emotion === "amazed" ? -5 : emotion === "serious" ? 2 : 0;
  const rightBrowY =
    emotion === "skeptical" ? 2 : emotion === "amazed" ? -5 : emotion === "serious" ? 2 : 0;
  const leftBrowRot =
    emotion === "serious" ? 12 : emotion === "skeptical" ? -10 : emotion === "confident" ? -4 : 0;
  const rightBrowRot =
    emotion === "serious" ? -12 : emotion === "skeptical" ? 8 : emotion === "confident" ? 4 : 0;

  return (
    <g
      transform={`translate(${x}, ${y + breathY}) scale(${flipX ? -scale : scale}, ${scale})`}
    >
      <defs>
        <linearGradient id="proSuitGrad" x1="0" y1="0" x2="0.8" y2="1">
          <stop offset="0%" stopColor={THEME.suitLight} />
          <stop offset="50%" stopColor={THEME.suitMid} />
          <stop offset="100%" stopColor={THEME.suitDark} />
        </linearGradient>
        <linearGradient id="proTieGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={THEME.goldBright} />
          <stop offset="100%" stopColor={THEME.gold} />
        </linearGradient>
        <linearGradient id="proSkinGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor={THEME.skinBase} />
          <stop offset="100%" stopColor={THEME.skinShadow} />
        </linearGradient>
      </defs>

      {/* Soft ground shadow */}
      <ellipse cx="0" cy="210" rx="88" ry="18" fill="#020617" opacity="0.55" />

      {/* Back / Left Arm */}
      {pose !== "arms_crossed" && (
        <g transform={`translate(-54, 18) rotate(${leftArmRot})`}>
          <rect x="-18" y="-10" width="34" height="118" rx="17" fill={THEME.suitDark} />
          {/* Cuff + Hand */}
          <rect x="-15" y="96" width="28" height="14" rx="4" fill="#E2E8F0" />
          <circle cx="-1" cy="118" r="14" fill={THEME.skinShadow} />
        </g>
      )}

      {/* Legs / Trousers (visible lower torso) */}
      <rect x="-44" y="128" width="38" height="82" rx="14" fill="#0B132B" />
      <rect x="6" y="128" width="38" height="82" rx="14" fill="#0F172A" />

      {/* Suit Jacket Torso */}
      <path
        d="M -64 16 C -64 -4, -44 -14, 0 -14 C 44 -14, 64 -4, 64 16 L 56 144 C 56 154, 46 160, 34 160 L -34 160 C -46 160, -56 154, -56 144 Z"
        fill="url(#proSuitGrad)"
      />

      {/* Crisp White Shirt V-Neck */}
      <polygon points="-24,-12 24,-12 0,62" fill="#F8FAFC" />

      {/* Gold Signature Tie */}
      <polygon points="-7,-10 7,-10 4,6 -4,6" fill={THEME.gold} />
      <polygon points="-5,6 5,6 10,56 0,68 -10,56" fill="url(#proTieGrad)" />

      {/* Jacket Lapels */}
      <polygon points="-24,-12 -46,6 -20,30 -28,38 0,64" fill="#172549" />
      <polygon points="24,-12 46,6 20,30 28,38 0,64" fill="#172549" />

      {/* Gold Pocket Square (channel signature detail) */}
      <polygon points="22,36 42,36 37,24 27,28" fill={THEME.emeraldBright} />
      <line x1="20" y1="38" x2="44" y2="38" stroke="#0B132B" strokeWidth="3" strokeLinecap="round" />

      {/* Jacket buttons */}
      <circle cx="0" cy="92" r="4.5" fill="#0B132B" />
      <circle cx="0" cy="118" r="4.5" fill="#0B132B" />

      {/* Neck */}
      <rect x="-14" y="-36" width="28" height="28" rx="10" fill={THEME.skinShadow} />

      {/* Articulated Head Group */}
      <g transform={`translate(0, -34) rotate(${headTilt})`}>
        {/* Ears */}
        <circle cx="-42" cy="-38" r="9" fill={THEME.skinShadow} />
        <circle cx="42" cy="-38" r="9" fill={THEME.skinBase} />

        {/* Head Silhouette (Clean Flat 2D Editorial Proportions) */}
        <rect
          x="-42"
          y="-86"
          width="84"
          height="94"
          rx="36"
          fill="url(#proSkinGrad)"
        />

        {/* Stylized Modern Hair */}
        <path
          d="M -45 -50 C -48 -88, -22 -106, 8 -104 C 36 -102, 50 -84, 46 -52 C 42 -66, 26 -72, 6 -72 C -16 -72, -34 -64, -45 -50 Z"
          fill={THEME.hairDark}
        />
        {/* Sleek hair swoop highlight */}
        <path
          d="M -20 -94 Q 6 -102 28 -88 Q 8 -90 -18 -84 Z"
          fill="#334155"
          opacity="0.7"
        />

        {/* Eyebrows */}
        <g transform={`translate(-16, ${-52 + leftBrowY}) rotate(${leftBrowRot})`}>
          <line x1="-10" y1="0" x2="10" y2="0" stroke={THEME.hairDark} strokeWidth="4" strokeLinecap="round" />
        </g>
        <g transform={`translate(18, ${-52 + rightBrowY}) rotate(${rightBrowRot})`}>
          <line x1="-10" y1="0" x2="10" y2="0" stroke={THEME.hairDark} strokeWidth="4" strokeLinecap="round" />
        </g>

        {/* Eyes */}
        <g transform="translate(0, -36)">
          {isBlinking ? (
            <>
              <path d="M -24 0 Q -16 5 -8 0" stroke={THEME.hairDark} strokeWidth="3.5" fill="none" strokeLinecap="round" />
              <path d="M 10 0 Q 18 5 26 0" stroke={THEME.hairDark} strokeWidth="3.5" fill="none" strokeLinecap="round" />
            </>
          ) : (
            <>
              <circle cx="-16" cy="0" r={emotion === "amazed" ? 9.5 : 7.5} fill="#FFFFFF" />
              <circle cx={-16 + lookX} cy={lookY} r="4.2" fill={THEME.hairDark} />
              <circle cx={-16 + lookX - 1.4} cy={lookY - 1.6} r="1.5" fill="#FFFFFF" />

              <circle cx="18" cy="0" r={emotion === "amazed" ? 9.5 : 7.5} fill="#FFFFFF" />
              <circle cx={18 + lookX} cy={lookY} r="4.2" fill={THEME.hairDark} />
              <circle cx={18 + lookX - 1.4} cy={lookY - 1.6} r="1.5" fill="#FFFFFF" />
            </>
          )}

          {/* Sleek Gold-Rim Editorial Glasses */}
          {glasses && (
            <g stroke={THEME.goldBright} strokeWidth="2.4" fill="rgba(255,255,255,0.06)">
              <rect x="-30" y="-12" width="28" height="23" rx="7" />
              <rect x="4" y="-12" width="28" height="23" rx="7" />
              <line x1="-2" y1="-2" x2="4" y2="-2" />
            </g>
          )}
        </g>

        {/* Minimalist Nose */}
        <path
          d="M 2 -28 L 6 -18 L 0 -17"
          fill="none"
          stroke="#C8845B"
          strokeWidth="2.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {/* Mouth (Lip-Sync + Emotion) */}
        <g transform="translate(2, -5)">
          {mouthOpen > 0.12 ? (
            <>
              <ellipse
                cx="0"
                cy="2"
                rx={9 + mouthOpen * 3}
                ry={3 + mouthOpen * 6.5}
                fill="#7F1D1D"
              />
              <rect x="-7" y="-2" width="14" height="3.2" rx="1.5" fill="#FFFFFF" />
            </>
          ) : emotion === "serious" || emotion === "skeptical" ? (
            <path d="M -10 2 Q 0 0 10 3" stroke="#7C2D12" strokeWidth="3.2" fill="none" strokeLinecap="round" />
          ) : emotion === "smirk" ? (
            <path d="M -10 3 Q 2 5 12 -2" stroke="#7C2D12" strokeWidth="3.2" fill="none" strokeLinecap="round" />
          ) : (
            <path d="M -11 0 Q 0 8 11 0" stroke="#7C2D12" strokeWidth="3.2" fill="none" strokeLinecap="round" />
          )}
        </g>
      </g>

      {/* Front / Right Articulated Arm */}
      {pose === "arms_crossed" ? (
        <g transform="translate(0, 48)">
          <rect x="-58" y="0" width="116" height="30" rx="15" fill={THEME.suitMid} stroke={THEME.suitDark} strokeWidth="3" />
        </g>
      ) : (
        <g transform={`translate(54, 18) rotate(${rightArmRot})`}>
          <rect x="-16" y="-10" width="34" height="114" rx="17" fill={THEME.suitLight} />
          {/* White cuff */}
          <rect x="-13" y="92" width="28" height="14" rx="4" fill="#F8FAFC" />
          {/* Hand */}
          <circle cx="1" cy="116" r="14" fill={THEME.skinBase} />

          {/* Optional Golden Casino Chip in Hand */}
          {pose === "holding_chip" && (
            <g transform={`translate(12, 120) rotate(${Math.sin(frame * 0.2) * 14})`}>
              <circle r="20" fill={THEME.gold} stroke={THEME.goldBright} strokeWidth="3.5" />
              <circle r="13" fill="none" stroke="#FFFBEB" strokeWidth="2.5" strokeDasharray="5 5" />
              <text
                x="0"
                y="6"
                textAnchor="middle"
                fill="#090F24"
                fontSize="16"
                fontWeight="900"
              >
                $
              </text>
            </g>
          )}
        </g>
      )}
    </g>
  );
};
