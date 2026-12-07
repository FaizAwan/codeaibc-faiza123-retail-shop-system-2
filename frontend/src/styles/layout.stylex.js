import * as stylex from "@stylexjs/stylex";
import { vars } from "./tokens.stylex.js";

// App shell: collapsible sidebar on desktop, stacked on mobile.
export const shell = stylex.create({
  app: {
    display: "grid",
    gridTemplateColumns: "240px 1fr",
    minHeight: "100vh",
    "@media (max-width: 860px)": { gridTemplateColumns: "1fr" },
  },
  sidebar: {
    backgroundColor: vars.ink,
    color: vars.surface,
    padding: vars.space4,
    display: "flex",
    flexDirection: "column",
    gap: vars.space4,
    "@media (max-width: 860px)": { display: "none" },
  },
  sidebarOpen: { "@media (max-width: 860px)": { display: "flex", position: "fixed", inset: 0, zIndex: 900 } },
  brand: { fontWeight: 700, fontSize: vars.textLg },
  nav: { display: "grid", gap: vars.space1 },
  navLink: {
    color: "#cbd5e1",
    textDecoration: "none",
    padding: `${vars.space2} ${vars.space3}`,
    borderRadius: vars.radiusSm,
    ":hover": { backgroundColor: "#1e293b", color: vars.surface },
    ":focus-visible": { outline: `3px solid ${vars.focus}` },
  },
  main: { display: "flex", flexDirection: "column", minWidth: 0 },
  topbar: {
    display: "flex",
    alignItems: "center",
    gap: vars.space3,
    padding: `${vars.space3} ${vars.space5}`,
    backgroundColor: vars.surface,
    borderBottomWidth: "1px",
    borderBottomStyle: "solid",
    borderBottomColor: vars.border,
  },
  content: { padding: vars.space5, display: "grid", gap: vars.space5, minWidth: 0 },
});

// Generic layout helpers.
export const grid = stylex.create({
  two: { display: "grid", gap: vars.space4, gridTemplateColumns: "repeat(2, minmax(0, 1fr))", "@media (max-width: 700px)": { gridTemplateColumns: "1fr" } },
  three: { display: "grid", gap: vars.space4, gridTemplateColumns: "repeat(3, minmax(0, 1fr))", "@media (max-width: 900px)": { gridTemplateColumns: "1fr" } },
  four: { display: "grid", gap: vars.space4, gridTemplateColumns: "repeat(4, minmax(0, 1fr))", "@media (max-width: 1000px)": { gridTemplateColumns: "repeat(2, minmax(0, 1fr))" }, "@media (max-width: 520px)": { gridTemplateColumns: "1fr" } },
  inline: { display: "flex", flexWrap: "wrap", gap: vars.space2, alignItems: "center" },
});

export const page = stylex.create({
  head: { display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: vars.space3 },
  container: { width: "min(1200px, 100% - 2rem)", marginInline: "auto" },
  section: { paddingBlock: vars.space7 },
  hero: { display: "grid", gap: vars.space6, gridTemplateColumns: "1.1fr 0.9fr", alignItems: "center", "@media (max-width: 860px)": { gridTemplateColumns: "1fr" } },
  // Touch-first POS layout: catalogue left, cart right, stacked on small screens.
  pos: { display: "grid", gap: vars.space4, gridTemplateColumns: "minmax(0, 1fr) 380px", alignItems: "start", "@media (max-width: 900px)": { gridTemplateColumns: "1fr" } },
  cta: { display: "flex", flexWrap: "wrap", gap: vars.space3 },
});

// Print styles for receipts and daily reports.
export const print = stylex.create({
  receipt80: { width: "80mm", margin: "0 auto", padding: vars.space3, fontFamily: "monospace", fontSize: "12px" },
  receiptA4: { width: "100%", maxWidth: "210mm", margin: "0 auto", padding: vars.space5 },
});