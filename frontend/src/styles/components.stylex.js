import * as stylex from "@stylexjs/stylex";
import { vars } from "./tokens.stylex.js";

// Base reset and typography. Applied once via the global entry.
export const base = stylex.create({
  root: {
    margin: 0,
    fontFamily: vars.fontSans,
    fontSize: vars.textBase,
    color: vars.ink,
    backgroundColor: vars.surfaceAlt,
    lineHeight: 1.55,
    WebkitFontSmoothing: "antialiased",
  },
  h1: { fontSize: vars.text2xl, lineHeight: 1.15, margin: 0, fontWeight: 700 },
  h2: { fontSize: vars.textXl, lineHeight: 1.2, margin: 0, fontWeight: 700 },
  h4: { fontSize: vars.textLg, margin: 0, fontWeight: 600 },
  muted: { color: vars.muted },
  visuallyHidden: {
    position: "absolute",
    width: "1px",
    height: "1px",
    overflow: "hidden",
    clip: "rect(0 0 0 0)",
    whiteSpace: "nowrap",
  },
  skipLink: {
    position: "absolute",
    left: vars.space4,
    top: "-100px",
    backgroundColor: vars.ink,
    color: vars.surface,
    padding: `${vars.space2} ${vars.space4}`,
    borderRadius: vars.radiusSm,
    ":focus": { top: vars.space4 },
  },
});

// Buttons: primary, secondary, ghost, danger, plus sizes and states.
export const button = stylex.create({
  base: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    gap: vars.space2,
    minHeight: "40px",
    paddingInline: vars.space4,
    borderRadius: vars.radiusMd,
    borderWidth: "1px",
    borderStyle: "solid",
    borderColor: "transparent",
    fontFamily: "inherit",
    fontSize: vars.textSm,
    fontWeight: 600,
    textDecoration: "none",
    cursor: "pointer",
    transitionProperty: "background-color, color, box-shadow, transform",
    transitionDuration: vars.motionFast,
    transitionTimingFunction: vars.easeOut,
    ":focus-visible": { outline: `3px solid ${vars.focus}`, outlineOffset: "2px" },
    ":active": { transform: "translateY(1px)" },
    ":disabled": { opacity: 0.55, cursor: "not-allowed" },
    "@media (prefers-reduced-motion: reduce)": { transitionDuration: "0ms" },
  },
  primary: {
    backgroundColor: vars.primary,
    color: vars.surface,
    boxShadow: vars.shadowSm,
    ":hover": { backgroundColor: vars.primaryHover },
  },
  secondary: {
    backgroundColor: vars.primarySoft,
    color: vars.primaryHover,
    ":hover": { backgroundColor: "#99f6e4" },
  },
  ghost: {
    backgroundColor: "transparent",
    color: vars.inkSoft,
    borderColor: vars.border,
    ":hover": { backgroundColor: vars.surface },
  },
  danger: {
    backgroundColor: vars.danger,
    color: vars.surface,
    ":hover": { backgroundColor: "#991b1b" },
  },
  block: { width: "100%" },
  lg: { minHeight: "52px", fontSize: vars.textBase, paddingInline: vars.space5 },
});

// Cards, alerts, badges.
export const surface = stylex.create({
  card: {
    backgroundColor: vars.surface,
    borderRadius: vars.radiusLg,
    borderWidth: "1px",
    borderStyle: "solid",
    borderColor: vars.border,
    boxShadow: vars.shadowSm,
    padding: vars.space5,
    transitionProperty: "box-shadow, transform",
    transitionDuration: vars.motionBase,
    transitionTimingFunction: vars.easeOut,
    ":hover": { boxShadow: vars.shadowMd },
  },
  alert: {
    padding: `${vars.space3} ${vars.space4}`,
    borderRadius: vars.radiusMd,
    borderLeftWidth: "4px",
    borderLeftStyle: "solid",
    marginBlock: vars.space3,
  },
  alertSuccess: { backgroundColor: vars.successSoft, color: vars.success, borderLeftColor: vars.success },
  alertWarning: { backgroundColor: vars.warningSoft, color: vars.warning, borderLeftColor: vars.warning },
  alertError: { backgroundColor: vars.dangerSoft, color: vars.danger, borderLeftColor: vars.danger },
  badge: {
    display: "inline-block",
    paddingInline: vars.space2,
    paddingBlock: "2px",
    borderRadius: vars.radiusPill,
    fontSize: "0.8125rem",
    fontWeight: 600,
  },
  badgeActive: { backgroundColor: vars.successSoft, color: vars.success },
  badgeExpired: { backgroundColor: vars.dangerSoft, color: vars.danger },
  badgePending: { backgroundColor: vars.warningSoft, color: vars.warning },
  kpi: { display: "grid", gap: vars.space1, "& strong": { fontSize: vars.textXl } },
});

// Form controls. Visible focus ring, labelled fields, error text.
export const form = stylex.create({
  field: { display: "grid", gap: vars.space1, marginBlock: vars.space3 },
  label: { fontSize: vars.textSm, fontWeight: 600, color: vars.inkSoft },
  input: {
    width: "100%",
    minHeight: "44px",
    paddingInline: vars.space3,
    borderRadius: vars.radiusMd,
    borderWidth: "1px",
    borderStyle: "solid",
    borderColor: vars.border,
    backgroundColor: vars.surface,
    color: vars.ink,
    fontFamily: "inherit",
    fontSize: vars.textBase,
    transitionProperty: "border-color, box-shadow",
    transitionDuration: vars.motionFast,
    ":focus": { outline: "none", borderColor: vars.focus, boxShadow: `0 0 0 3px rgba(37,99,235,0.25)` },
    ":disabled": { opacity: 0.6 },
  },
  error: { color: vars.danger, fontSize: vars.textSm },
  hp: { position: "absolute", left: "-10000px", width: "1px", height: "1px", overflow: "hidden" },
});

// Tables. On small screens the wrapper scrolls inside its own box.
export const table = stylex.create({
  wrap: { overflowX: "auto", borderRadius: vars.radiusLg, backgroundColor: vars.surface, boxShadow: vars.shadowSm },
  table: { width: "100%", borderCollapse: "collapse", fontSize: vars.textSm },
  th: {
    textAlign: "left",
    padding: vars.space3,
    backgroundColor: vars.surfaceAlt,
    color: vars.muted,
    fontWeight: 600,
    borderBottomWidth: "1px",
    borderBottomStyle: "solid",
    borderBottomColor: vars.border,
  },
  td: { padding: vars.space3, borderBottomWidth: "1px", borderBottomStyle: "solid", borderBottomColor: vars.border },
  rowHover: { ":hover": { backgroundColor: vars.surfaceAlt } },
});

// Toasts and skeleton loaders.
export const feedback = stylex.create({
  region: {
    position: "fixed",
    right: vars.space4,
    bottom: vars.space4,
    display: "grid",
    gap: vars.space2,
    zIndex: 1000,
    maxWidth: "min(92vw, 360px)",
  },
  toast: {
    backgroundColor: vars.ink,
    color: vars.surface,
    padding: `${vars.space3} ${vars.space4}`,
    borderRadius: vars.radiusMd,
    boxShadow: vars.shadowMd,
  },
  skeleton: {
    height: "16px",
    borderRadius: vars.radiusSm,
    backgroundColor: vars.border,
    animationName: stylex.keyframes({
      "0%": { opacity: 0.5 },
      "50%": { opacity: 1 },
      "100%": { opacity: 0.5 },
    }),
    animationDuration: "1.2s",
    animationIterationCount: "infinite",
  },
});