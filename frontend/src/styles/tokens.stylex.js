import * as stylex from "@stylexjs/stylex";

// Design tokens. Every colour, space, radius, type size, shadow and motion
// value in the app comes from here.
export const vars = stylex.defineVars({
  primary: "#0f766e",
  primaryHover: "#0d5f59",
  primarySoft: "#ccfbf1",
  ink: "#0f172a",
  inkSoft: "#334155",
  muted: "#5b6472",
  surface: "#ffffff",
  surfaceAlt: "#f6f8fa",
  border: "#d9dee5",
  success: "#166534",
  successSoft: "#dcfce7",
  warning: "#92400e",
  warningSoft: "#fef3c7",
  danger: "#b91c1c",
  dangerSoft: "#fee2e2",
  focus: "#2563eb",

  space1: "4px",
  space2: "8px",
  space3: "12px",
  space4: "16px",
  space5: "24px",
  space6: "32px",
  space7: "48px",
  space8: "64px",

  radiusSm: "6px",
  radiusMd: "10px",
  radiusLg: "16px",
  radiusPill: "999px",

  shadowSm: "0 1px 2px rgba(15,23,42,0.06)",
  shadowMd: "0 6px 20px rgba(15,23,42,0.08)",

  motionFast: "150ms",
  motionBase: "220ms",
  easeOut: "cubic-bezier(0.2, 0.8, 0.2, 1)",

  fontSans: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
  textSm: "clamp(0.875rem, 0.85rem + 0.1vw, 0.95rem)",
  textBase: "clamp(1rem, 0.96rem + 0.2vw, 1.0625rem)",
  textLg: "clamp(1.125rem, 1.05rem + 0.4vw, 1.25rem)",
  textXl: "clamp(1.5rem, 1.2rem + 1.2vw, 2.25rem)",
  text2xl: "clamp(2rem, 1.5rem + 2.2vw, 3.5rem)",
});

export const colors = {
  primary: vars.primary,
};