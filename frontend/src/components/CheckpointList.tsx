import type { Checkpoint } from "../api/types";
import { formatEta } from "../lib/format";
import { RISK_LABELS, riskColor } from "../lib/riskColors";
import styles from "./CheckpointList.module.css";

export default function CheckpointList({ checkpoints }: { checkpoints: Checkpoint[] }) {
  return <div className={styles.list}>{checkpoints.map(checkpoint => <article key={checkpoint.mile} className={styles.row}>
    <span className={styles.dot} style={{ background: riskColor(checkpoint.level) }} />
    <div><strong>{checkpoint.mile.toFixed(1)} mi · {RISK_LABELS[checkpoint.level]}</strong><small>{formatEta(checkpoint.eta)}</small></div>
  </article>)}</div>;
}
