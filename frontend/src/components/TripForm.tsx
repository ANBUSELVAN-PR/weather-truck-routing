import { useState, type FormEvent } from "react";
import type { PlanRequest } from "../api/types";
import styles from "./TripForm.module.css";

interface Props { loading: boolean; onSubmit: (request: PlanRequest) => void }

export default function TripForm({ loading, onSubmit }: Props) {
  const defaultDeparture = new Date(Date.now() + 60 * 60 * 1000).toISOString().slice(0, 16);
  const [origin, setOrigin] = useState("Dallas, TX");
  const [destination, setDestination] = useState("Austin, TX");
  const [departureTime, setDepartureTime] = useState(defaultDeparture);
  const [loadWeightLb, setLoadWeightLb] = useState(30000);
  const [intervalMiles, setIntervalMiles] = useState<10 | 25 | 50>(25);

  function submit(event: FormEvent) {
    event.preventDefault();
    const date = new Date(departureTime);
    onSubmit({ origin, destination, departureTime: date.toISOString(), loadWeightLb, intervalMiles });
  }

  return <form className={styles.form} onSubmit={submit}>
    <label>Origin<input value={origin} onChange={event => setOrigin(event.target.value)} required /></label>
    <label>Destination<input value={destination} onChange={event => setDestination(event.target.value)} required /></label>
    <label>Departure<div className={styles.localLabel}>Browser time</div><input type="datetime-local" value={departureTime} onChange={event => setDepartureTime(event.target.value)} required /></label>
    <label>Load weight (lb)<input type="number" min="1" max="80000" value={loadWeightLb} onChange={event => setLoadWeightLb(Number(event.target.value))} required /></label>
    <fieldset><legend>Weather interval</legend><div className={styles.segmented}>{([10, 25, 50] as const).map(value => <label key={value}><input type="radio" name="interval" checked={intervalMiles === value} onChange={() => setIntervalMiles(value)} /><span>{value} mi</span></label>)}</div></fieldset>
    <button type="submit" disabled={loading}>{loading ? "Planning..." : "Plan route"}</button>
  </form>;
}
