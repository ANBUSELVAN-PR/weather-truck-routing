export const RISK_COLORS = ["#3a9d66", "#e2b93b", "#ed7d31", "#c43d3d", "#5b2d82"] as const;
export const RISK_LABELS = ["Low", "Moderate", "High", "Severe", "No Travel"] as const;

export function riskColor(level: number): string {
  return RISK_COLORS[level] ?? RISK_COLORS[0];
}
