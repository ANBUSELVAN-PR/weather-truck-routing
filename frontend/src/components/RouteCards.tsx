import type { RouteOption } from "../api/types";
import { formatDuration, formatEta } from "../lib/format";
import { RISK_LABELS, riskColor } from "../lib/riskColors";
import styles from "./RouteCards.module.css";

interface Props { routes: RouteOption[]; selectedId: string; recommendedId: string; onSelect: (id: string) => void }

export default function RouteCards({ routes, selectedId, recommendedId, onSelect }: Props) {
  return <div className={styles.list}>{routes.map(route => {
    const checkpoint = route.checkpoints.at(-1);
    return <button key={route.id} type="button" className={`${styles.card} ${selectedId === route.id ? styles.selected : ""}`} onClick={() => onSelect(route.id)}>
      {route.rank === 1 && route.id === recommendedId && <span className={styles.badge}>Recommended</span>}
      <strong>Rank {route.rank}</strong>
      <span>{route.distanceMiles.toFixed(1)} mi · {formatDuration(route.durationMinutes)}</span>
      <span>Arrival: {checkpoint ? formatEta(checkpoint.eta) : "-"}</span>
      <span>Worst: <b style={{ color: riskColor(route.summary.worstLevel) }}>{RISK_LABELS[route.summary.worstLevel]}</b> · Avg risk {route.summary.averageRisk.toFixed(2)}</span>
      <span className={styles.reason}>{route.rankReason}</span>
    </button>;
  })}</div>;
}
