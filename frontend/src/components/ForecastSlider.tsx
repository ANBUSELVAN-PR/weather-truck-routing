import styles from "./ForecastSlider.module.css";

interface Props { frame: number; startTime: string; opacity: number; enabled: boolean; onFrame: (frame: number) => void; onOpacity: (opacity: number) => void; onEnabled: (enabled: boolean) => void }

export default function ForecastSlider({ frame, startTime, opacity, enabled, onFrame, onOpacity, onEnabled }: Props) {
  const date = new Date(new Date(startTime).getTime() + frame * 3600000);
  const localTime = new Intl.DateTimeFormat(undefined, { year: "numeric", month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZoneName: "short" }).format(date);
  return <section className={styles.slider}>
    <label className={styles.toggle}><input type="checkbox" checked={enabled} onChange={event => onEnabled(event.target.checked)} /><span>Weather heatmap</span></label>
    <div className={styles.time}><strong>Hour +{frame}</strong><small>{localTime}</small></div>
    <input aria-label="Forecast hour" type="range" min="0" max="48" value={frame} onChange={event => onFrame(Number(event.target.value))} />
    <label className={styles.opacity}>Opacity <input aria-label="Heatmap opacity" type="range" min="10" max="100" value={opacity} onChange={event => onOpacity(Number(event.target.value))} /></label>
  </section>;
}
