import { RISK_COLORS, RISK_LABELS } from "../lib/riskColors";
import styles from "./Legend.module.css";

export default function Legend() {
  return <div className={styles.legend} aria-label="Risk legend">{RISK_LABELS.map((label, index) => <span key={label}><i style={{ background: RISK_COLORS[index] }} />{label}</span>)}</div>;
}
