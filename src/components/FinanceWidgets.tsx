import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { THEME } from "../theme";

export const CasinoEdgeChart: React.FC<{
  localFrame: number;
  compact?: boolean;
}> = ({ localFrame, compact = false }) => {
  const { fps } = useVideoConfig();

  const cardPop = spring({
    frame: localFrame,
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  const houseBar = interpolate(localFrame, [10, 48], [0, 52.6], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const playerBar = interpolate(localFrame, [16, 54], [0, 47.4], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const lineDraw = interpolate(localFrame, [35, 115], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.quad),
  });

  return (
    <div
      style={{
        background: THEME.bgCard,
        border: "2px solid rgba(245, 158, 11, 0.45)",
        borderRadius: 24,
        padding: compact ? "20px 24px" : "24px 30px",
        backdropFilter: "blur(10px)",
        boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
        transform: `translateY(${(1 - cardPop) * 32}px) scale(${0.94 + cardPop * 0.06})`,
        opacity: cardPop,
        fontFamily: THEME.fontFamily,
        width: compact ? "100%" : 520,
      }}
    >
      <div
        style={{
          fontSize: 14,
          fontWeight: 800,
          letterSpacing: 2,
          color: THEME.goldBright,
          marginBottom: 8,
        }}
      >
        VENTAJA MATEMÁTICA · RULETA AMERICANA
      </div>

      {/* Bar 1: House */}
      <div style={{ marginBottom: 14 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            fontSize: 18,
            fontWeight: 800,
            color: THEME.cream,
            marginBottom: 6,
          }}
        >
          <span>LA CASA</span>
          <span style={{ color: THEME.emeraldBright }}>{houseBar.toFixed(1)}%</span>
        </div>
        <div
          style={{
            height: 18,
            borderRadius: 99,
            background: "rgba(148, 163, 184, 0.16)",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              width: `${(houseBar / 60) * 100}%`,
              height: "100%",
              borderRadius: 99,
              background: `linear-gradient(90deg, ${THEME.emerald}, ${THEME.emeraldBright})`,
            }}
          />
        </div>
      </div>

      {/* Bar 2: Player */}
      <div style={{ marginBottom: 20 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            fontSize: 18,
            fontWeight: 800,
            color: THEME.cream,
            marginBottom: 6,
          }}
        >
          <span>EL APOSTADOR</span>
          <span style={{ color: THEME.crimsonSoft }}>{playerBar.toFixed(1)}%</span>
        </div>
        <div
          style={{
            height: 18,
            borderRadius: 99,
            background: "rgba(148, 163, 184, 0.16)",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              width: `${(playerBar / 60) * 100}%`,
              height: "100%",
              borderRadius: 99,
              background: `linear-gradient(90deg, ${THEME.crimson}, ${THEME.crimsonSoft})`,
            }}
          />
        </div>
      </div>

      {/* Declining Bankroll Curve over 1,000 bets */}
      <div style={{ fontSize: 13, fontWeight: 700, color: THEME.slate, marginBottom: 6 }}>
        TU CAPITAL TRAS 1.000 APUESTAS
      </div>
      <svg width="100%" height="96" viewBox="0 0 460 96">
        <line x1="0" y1="84" x2="460" y2="84" stroke="rgba(148,163,184,0.22)" strokeWidth="1.5" />
        <line x1="0" y1="24" x2="460" y2="24" stroke="rgba(148,163,184,0.12)" strokeDasharray="5 6" />
        <path
          d="M 8 24 L 68 14 L 122 36 L 178 28 L 236 52 L 296 48 L 360 70 L 448 84"
          fill="none"
          stroke={THEME.crimson}
          strokeWidth="5"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray="540"
          strokeDashoffset={540 * (1 - lineDraw)}
        />
        {lineDraw > 0.92 && (
          <circle cx="448" cy="84" r="7" fill={THEME.crimsonSoft} />
        )}
      </svg>
    </div>
  );
};

export const FallingChipsOverlay: React.FC<{ localFrame: number }> = ({ localFrame }) => {
  const chips = [
    { x: 185, delay: 18, color: THEME.crimson },
    { x: 245, delay: 30, color: THEME.gold },
    { x: 215, delay: 44, color: THEME.emerald },
    { x: 270, delay: 56, color: THEME.crimson },
  ];

  return (
    <g>
      {chips.map((c, idx) => {
        const t = Math.max(0, localFrame - c.delay);
        const y = interpolate(t, [0, 38], [260, 610], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.in(Easing.quad),
        });
        const opacity = interpolate(t, [0, 4, 30, 38], [0, 1, 1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        const rot = t * (idx % 2 === 0 ? 9 : -11);
        return (
          <g key={idx} transform={`translate(${c.x}, ${y}) rotate(${rot})`} opacity={opacity}>
            <circle r="18" fill={c.color} stroke="#FFFBEB" strokeWidth="3" />
            <circle r="11" fill="none" stroke="#FFFBEB" strokeWidth="2" strokeDasharray="4 4" />
          </g>
        );
      })}
    </g>
  );
};

export const EditorialSubtitle: React.FC<{
  text: string;
  highlight?: string;
  isVertical?: boolean;
}> = ({ text, highlight, isVertical = false }) => {
  const frame = useCurrentFrame();
  const pop = interpolate(frame % 15, [0, 4], [0.98, 1], { extrapolateRight: "clamp" });

  const parts = highlight ? text.split(highlight) : [text];

  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        bottom: isVertical ? 210 : 38,
        transform: `translateX(-50%) scale(${pop})`,
        background: "rgba(9, 15, 36, 0.86)",
        border: "1.5px solid rgba(250, 204, 21, 0.35)",
        padding: isVertical ? "14px 28px" : "12px 26px",
        borderRadius: 16,
        maxWidth: isVertical ? "88%" : "78%",
        textAlign: "center",
        fontFamily: THEME.fontFamily,
        fontSize: isVertical ? 36 : 26,
        fontWeight: 800,
        color: THEME.cream,
        lineHeight: 1.25,
        boxShadow: "0 12px 32px rgba(0,0,0,0.5)",
      }}
    >
      {highlight && parts.length === 2 ? (
        <>
          {parts[0]}
          <span style={{ color: THEME.goldBright }}>{highlight}</span>
          {parts[1]}
        </>
      ) : (
        text
      )}
    </div>
  );
};
